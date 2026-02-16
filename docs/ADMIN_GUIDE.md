# Admin Guide (Content Editors)

This guide is for non-developers who manage content and SEO in Django Admin.

## Logging in

Go to `/admin/` and sign in with your staff account.

## Locations and Services

- **Locations**: Cities or regions. Add name and slug (URL-friendly). You can set a parent for hierarchy. Only active locations appear on the site.
- **Services**: Offerings (e.g. “Plumbing”, “HVAC”). Add name, slug, and optional description. Only active services are used.

Slugs must be unique and lowercase; they appear in the page URL (e.g. `plumbing`, `new-york`).

## Page templates

Templates define the layout of a page. Developers add new template keys and paths; in Admin you only **choose** which template a page uses. The default is used if none is selected.

## Service × Location pages

Each combination of one Service and one Location has one page. The URL is always:

`/<service_slug>/<location_slug>/`

Example: Service “Plumbing” (slug `plumbing`) + Location “New York” (slug `new-york`) → `/plumbing/new-york/`.

For each page you can:

- **Template**: Choose which page template to use.
- **SEO**: Link or create SEO metadata (title, description, canonical, robots).
- **Is indexable**: Turn on when the page is ready to be in the sitemap and indexed by search engines. Leave off until content is ready.
- **Content ready**: Check when the page has enough real content (avoids “thin” pages).
- **Override content**: Optional main text for this page. If empty, the service description or a default message is shown.

**Bulk actions**: In the list view you can select multiple pages and use “Mark as indexable” or “Mark as noindex”.

## SEO metadata

Use SEO metadata to set:

- **Meta title** (and optional **OG title**)
- **Meta description** (and **OG description**)
- **Canonical URL** (leave blank to use the default page URL)
- **Robots** (e.g. `index, follow` or `noindex, nofollow`)

You can attach one SEO metadata record to a Service × Location page (via the page’s “SEO” field in Admin).

## Redirects

Use Redirects when you change URLs or migrate from an old site. Add:

- **Old path**: The previous URL path (e.g. `/old-page/`)
- **New path**: The new URL path or full URL (e.g. `/new-page/` or `https://example.com/new-page/`)
- **Status code**: Usually **301** (permanent redirect)
- **Is active**: Must be checked for the redirect to work

Old URLs will then send visitors and search engines to the new URL with a 301 response. Do not return a normal page (200) for moved content; always use a redirect.

## Generating many pages at once

A developer or someone with shell access can run:

`python manage.py generate_service_location_pages`

This creates a Service × Location page for every active Service and Location that doesn’t already have one. New pages start as not indexable and not content-ready until you edit and publish them.

## Weekly checks (suggested)

- Review new or updated Service × Location pages and set “Content ready” / “Is indexable” where appropriate.
- Add or update SEO metadata for important pages.
- When you change or retire a URL, add a Redirect from the old path to the new one.
