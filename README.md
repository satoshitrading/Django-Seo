# SEO-Driven Django Platform

Server-rendered, SEO-first Django platform that scales Service × Location pages with admin-controlled content, canonical discipline, redirect safety, and production-ready caching.

## Requirements

- Python 3.12+
- PostgreSQL (or set `USE_SQLITE=1` for local dev with SQLite)
- Optional: Redis for production caching

## Setup

1. Clone and enter the project:
   ```bash
   cd demo
   ```

2. Create a virtualenv and install dependencies:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   pip install -r requirements/base.txt
   ```

3. Copy environment example and set variables:
   ```bash
   copy .env.example .env
   ```
   For local dev with SQLite: set `USE_SQLITE=1`. For PostgreSQL, set `POSTGRES_*` as needed.

4. Run migrations:
   ```bash
   python manage.py migrate
   ```

5. Create a superuser and run the server:
   ```bash
   python manage.py createsuperuser
   python manage.py runserver
   ```

6. Open http://localhost:8000/admin/ to manage Locations, Services, Page templates, SEO metadata, Service × Location pages, and Redirects.

## Environment variables

| Variable | Description |
|----------|-------------|
| `DJANGO_SECRET_KEY` | Secret key (required in production) |
| `DJANGO_DEBUG` | Set to false in production |
| `ALLOWED_HOSTS` | Comma-separated hosts |
| `SITE_URL` | Full site URL for canonicals and sitemap (e.g. https://example.com) |
| `USE_SQLITE` | Set to 1 for SQLite (local dev only) |
| `POSTGRES_*` | Database connection (when not using SQLite) |
| `REDIS_URL` | Redis URL for staging/production cache |
| `PAGE_CACHE_TIMEOUT` | Seconds to cache page HTML (default 3600) |

## Main commands

- **Generate all Service × Location pages**:  
  `python manage.py generate_service_location_pages [--dry-run] [--default-template=default]`
- **Import redirects from CSV**:  
  `python manage.py import_redirects path/to/redirects.csv [--dry-run] [--clear]`  
  CSV columns: `old_path`, `new_path`, optional `status_code` (default 301).

## URLs

- **Page URL pattern**: `/<service_slug>/<location_slug>/` (e.g. `/plumbing/new-york/`)
- **Sitemap**: `/sitemap.xml`
- **Robots**: `/robots.txt`
- **Admin**: `/admin/`

## Documentation

- [Deployment](docs/DEPLOYMENT.md) — Nginx, Gunicorn, CDN, caching, checklist
- [Admin guide](docs/ADMIN_GUIDE.md) — For content editors
- [Architecture](docs/ARCHITECTURE.md) — High-level design
