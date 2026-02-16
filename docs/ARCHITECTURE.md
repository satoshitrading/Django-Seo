# Architecture (High Level)

## Overview

- **Server-rendered only**: Every page is full HTML from Django templates. No SPA-only routes.
- **Admin as CMS**: Locations, Services, page templates, and SEO metadata are managed in Django Admin.
- **Scale**: One indexable page per (Service × Location) with rules to avoid thin or duplicate content.

## Flow

1. **Request** hits Nginx → Gunicorn → Django.
2. **RedirectMiddleware**: If the path matches a Redirect, return 301 and stop.
3. **URL routing**: Main pattern is `/<service_slug>/<location_slug>/` → `service_location_page` view.
4. **View**: Loads `ServiceLocationPage` (with service, location, template, seo). Checks per-page cache; on miss, renders template and caches HTML.
5. **Template**: Base template outputs canonical, meta, and optional JSON-LD. Page template shows content and related links.
6. **Sitemap/robots**: `/sitemap.xml` and `/robots.txt` are served by Django (sitemaps and a simple view).

## Data model

- **Location**: name, slug, optional parent, is_active.
- **Service**: name, slug, description, is_active.
- **PageTemplate**: key and template_path (admin chooses template per page).
- **SEOMetadata**: meta_title, meta_description, canonical_url, robots, og_*, extra_meta.
- **ServiceLocationPage**: One per (Service × Location); links to template and optional SEOMetadata; is_indexable, content_ready, override_content; thin-content guard uses content_ready and word count.
- **Redirect**: old_path, new_path, status_code (301), is_active.

## SEO

- **Canonical**: One canonical URL per page (from SEOMetadata or built from slugs); output in `<link rel="canonical">`.
- **Sitemap**: Only indexable pages that pass the thin-content guard; lastmod from `updated_at`.
- **Robots**: View serves robots.txt; disallow /admin/; link to sitemap.
- **Schema**: JSON-LD (Service, Place) injected per page.
- **Internal linking**: Related pages (same location or same service) in template.

## Caching

- **Redirects**: Map of old_path → (new_path, status_code) cached (e.g. Redis); invalidated on Redirect save/delete.
- **Pages**: HTML cached per (page id + updated_at) with TTL; updated pages get a new key automatically.

## Performance

- Database: Indexes on (service_id, location_id), slugs, redirect old_path. Views use select_related/prefetch_related where needed.
- Static: collectstatic; serve via CDN (e.g. CloudFront) or Nginx with cache headers.
- Optional: Full-page cache at CDN; invalidate on publish.
