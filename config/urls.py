from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.pages.sitemaps import ServiceLocationSitemap, StaticSitemap
from apps.pages.views_errors import handler404

sitemaps = {
    "service_location": ServiceLocationSitemap,
    "static": StaticSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
    path("robots.txt", include("apps.pages.urls_robots")),
    path("", include("apps.pages.urls")),
]
