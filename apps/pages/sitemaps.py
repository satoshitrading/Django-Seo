from django.contrib.sitemaps import Sitemap
from django.utils import timezone

from apps.pages.models import ServiceLocationPage


class ServiceLocationSitemap(Sitemap):
    """Sitemap for Service × Location pages; only indexable pages with content ready."""

    changefreq = "weekly"
    priority = 0.7
    limit = 50000

    def items(self):
        qs = (
            ServiceLocationPage.objects.filter(
                is_indexable=True,
                service__is_active=True,
                location__is_active=True,
            )
            .select_related("service", "location")
            .order_by("service__slug", "location__slug")
        )
        return [p for p in qs if p.should_be_indexable()]

    def lastmod(self, obj):
        return obj.updated_at or timezone.now()

    def location(self, obj):
        return obj.get_canonical_path()


class StaticSitemap(Sitemap):
    """Static/core pages (e.g. homepage if added)."""

    changefreq = "monthly"
    priority = 0.5

    def items(self):
        return []

    def location(self, item):
        return "/"
