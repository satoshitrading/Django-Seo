import json

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render

from apps.cms.models import PageTemplate
from apps.pages.models import ServiceLocationPage

PAGE_CACHE_TIMEOUT = getattr(settings, "PAGE_CACHE_TIMEOUT", 3600)
PAGE_CACHE_KEY_PREFIX = "slp"


def _related_pages(page, max_links=8):
    """Internal linking: same location (other services) and same service (other locations)."""
    from apps.pages.models import ServiceLocationPage

    same_location = (
        ServiceLocationPage.objects.filter(
            location=page.location,
            service__is_active=True,
        )
        .exclude(pk=page.pk)
        .select_related("service", "location")[: max_links // 2]
    )
    same_service = (
        ServiceLocationPage.objects.filter(
            service=page.service,
            location__is_active=True,
        )
        .exclude(pk=page.pk)
        .select_related("service", "location")[: max_links // 2]
    )
    return list(same_location) + list(same_service)


def _json_ld_schema(page, canonical_url):
    """Build JSON-LD for LocalBusiness + Service."""
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Service",
                "name": page.service.name,
                "description": page.service.description or None,
                "url": canonical_url,
            },
            {
                "@type": "Place",
                "name": page.location.name,
            },
        ],
    }
    return json.dumps(schema, indent=2) if schema else ""


def service_location_page(request, service_slug, location_slug):
    """Server-rendered page for one Service × Location. Clean URL: /<service_slug>/<location_slug>/"""
    page = get_object_or_404(
        ServiceLocationPage.objects.select_related("service", "location", "template", "seo"),
        service__slug=service_slug,
        location__slug=location_slug,
        service__is_active=True,
        location__is_active=True,
    )
    cache_key = f"{PAGE_CACHE_KEY_PREFIX}:{page.id}:{page.updated_at.timestamp()}"
    cached = cache.get(cache_key)
    if cached is not None:
        return HttpResponse(cached, content_type="text/html; charset=utf-8")

    template = page.template
    if template and template.is_active:
        template_path = template.template_path
    else:
        template_path = "pages/service_location/default.html"

    canonical_url = None
    if page.seo and page.seo.canonical_url:
        canonical_url = page.seo.canonical_url
    else:
        canonical_url = page.get_canonical_url(request)

    indexable = page.is_indexable and page.should_be_indexable()
    robots = (page.seo.robots or "").strip() if page.seo else ""
    if not indexable and "noindex" not in robots:
        robots = ("noindex, nofollow" if robots else "noindex, nofollow").strip()

    meta_title = (page.seo.meta_title or f"{page.service.name} in {page.location.name}") if page.seo else f"{page.service.name} in {page.location.name}"
    meta_description = (page.seo.meta_description or "") if page.seo else ""

    context = {
        "page": page,
        "canonical_url": canonical_url,
        "meta_title": meta_title,
        "meta_description": meta_description,
        "robots": robots,
        "indexable": indexable,
        "related_pages": _related_pages(page),
        "json_ld_schema": _json_ld_schema(page, canonical_url),
    }
    response = render(request, template_path, context)
    cache.set(cache_key, response.content, PAGE_CACHE_TIMEOUT)
    return response
