from django.conf import settings
from django.http import HttpResponse
from django.views.generic import View


class RobotsTxtView(View):
    """Serve robots.txt: allow crawlers, point to sitemap, disallow admin."""

    def get(self, request):
        site_url = getattr(settings, "SITE_URL", request.build_absolute_uri("/").rstrip("/"))
        sitemap_url = f"{site_url}/sitemap.xml"
        lines = [
            "User-agent: *",
            "Allow: /",
            "Disallow: /admin/",
            f"Sitemap: {sitemap_url}",
        ]
        return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")
