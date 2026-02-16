# Deployment

## Stack

- **App**: Django 5.x, Gunicorn
- **Database**: PostgreSQL (RDS or self-hosted)
- **Cache**: Redis (ElastiCache or self-hosted)
- **Static**: S3 + CloudFront (or Nginx local)
- **Web server**: Nginx (reverse proxy)

## Environment variables (production)

Set in the environment or use AWS Parameter Store / Secrets Manager:

- `DJANGO_SECRET_KEY`
- `DJANGO_SETTINGS_MODULE=config.settings.production`
- `ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com`
- `SITE_URL=https://www.yourdomain.com`
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`
- `REDIS_URL=redis://...`
- `PAGE_CACHE_TIMEOUT` (optional, default 3600)

## Run commands

```bash
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn config.wsgi:application -b 0.0.0.0:8000 -w 4
```

For production settings:

```bash
export DJANGO_SETTINGS_MODULE=config.settings.production
gunicorn config.wsgi:application -b 0.0.0.0:8000 -w 4
```

## Nginx

See `docker/nginx.conf.example`. Point `proxy_pass` to Gunicorn and set `X-Forwarded-Proto` and `Host` so Django sees the correct scheme and host.

## CDN (CloudFront)

1. Origin: your Nginx/application server or an S3 bucket for static.
2. For static: run `collectstatic`, upload to S3, set `STATIC_URL` to the CloudFront URL (or use `django-storages` with S3/CloudFront).
3. Optional: cache full HTML at CloudFront; create invalidation on publish (e.g. on `ServiceLocationPage` save).

## Caching

- **Redirects**: Cached in Redis (key `REDIRECT_CACHE_KEY`); invalidated when a `Redirect` is saved or deleted in admin.
- **Pages**: Per-page cache key includes `page.id` and `page.updated_at`; TTL `PAGE_CACHE_TIMEOUT`. New/updated pages get a new key; old keys expire.

## Checklist before go-live

- [ ] All old URLs have 301 redirects in the `Redirect` model.
- [ ] `robots.txt` and `sitemap.xml` are reachable and correct.
- [ ] Canonical URLs use `SITE_URL` (HTTPS).
- [ ] Database indexes in place; no N+1 on key views.
