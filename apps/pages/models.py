from django.db import models

from apps.cms.models import Location, PageTemplate, SEOMetadata, Service


class ServiceLocationPage(models.Model):
    """One row per (Service × Location): canonical page with template and content overrides."""

    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="location_pages")
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name="service_pages")
    template = models.ForeignKey(
        PageTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pages",
    )
    seo = models.OneToOneField(
        SEOMetadata,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="service_location_page",
    )
    is_indexable = models.BooleanField(
        default=False,
        help_text="Include in sitemap and allow indexing; set False until content is ready.",
    )
    content_ready = models.BooleanField(
        default=False,
        help_text="Mark true when page has sufficient content (used by thin-content guard).",
    )
    min_word_count = models.PositiveIntegerField(
        default=300,
        help_text="Minimum word count for indexable; used if content_ready is not set.",
    )
    override_content = models.TextField(
        blank=True,
        help_text="Optional main content override for this page.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [["service", "location"]]
        ordering = ["service", "location"]
        indexes = [
            models.Index(fields=["service", "location"]),
            models.Index(fields=["is_indexable"]),
        ]

    def __str__(self):
        return f"{self.service.slug} × {self.location.slug}"

    def get_canonical_path(self):
        """Clean URL: /<service_slug>/<location_slug>/"""
        return f"/{self.service.slug}/{self.location.slug}/"

    def get_canonical_url(self, request=None):
        """Full canonical URL; uses SITE_URL from settings or request."""
        from django.conf import settings

        base = getattr(settings, "SITE_URL", None) or (request.build_absolute_uri("/").rstrip("/") if request else "")
        return f"{base}{self.get_canonical_path().lstrip('/')}" if base else self.get_canonical_path()

    def should_be_indexable(self):
        """Thin-content guard: indexable only if content_ready or override_content meets min_word_count."""
        if not self.content_ready and not self.override_content.strip():
            return False
        if self.content_ready:
            return True
        words = len(self.override_content.split())
        return words >= self.min_word_count
