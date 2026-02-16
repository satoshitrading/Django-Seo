from django.db import models


class Location(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["slug"]), models.Index(fields=["is_active"])]

    def __str__(self):
        return self.name


class Service(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["slug"]), models.Index(fields=["is_active"])]

    def __str__(self):
        return self.name


class PageTemplate(models.Model):
    """Admin-defined template key mapped to a Django template path."""

    key = models.SlugField(max_length=100, unique=True)
    name = models.CharField(max_length=255, help_text="Human-readable name for admin")
    template_path = models.CharField(
        max_length=255,
        help_text="Django template path, e.g. pages/service_location/default.html",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.key})"


class SEOMetadata(models.Model):
    """Optional per-entity SEO; can be linked to ServiceLocationPage or used as shared defaults."""

    meta_title = models.CharField(max_length=70, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    canonical_url = models.URLField(blank=True)
    robots = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g. index, follow or noindex, nofollow",
    )
    og_title = models.CharField(max_length=100, blank=True)
    og_description = models.TextField(blank=True)
    og_image = models.URLField(blank=True)
    extra_meta = models.JSONField(
        default=dict,
        blank=True,
        help_text="Extra meta tags as key-value pairs",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "SEO metadata"
        verbose_name_plural = "SEO metadata"

    def __str__(self):
        return self.meta_title or "(no title)"
