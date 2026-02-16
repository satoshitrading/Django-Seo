from django.conf import settings
from django.http import HttpResponsePermanentRedirect, HttpResponseRedirect
from django.utils.deprecation import MiddlewareMixin


def get_redirect_map():
    """Load active redirects into a path -> (new_path, status_code) map; use cache if configured."""
    from apps.redirects.models import Redirect

    cache_key = getattr(settings, "REDIRECT_CACHE_KEY", "redirects:map")
    cache_ttl = getattr(settings, "REDIRECT_CACHE_TTL", 3600)
    cache = getattr(settings, "CACHES", {}).get("default", {})

    if cache.get("BACKEND"):
        from django.core.cache import cache as cache_backend

        redirect_map = cache_backend.get(cache_key)
        if redirect_map is not None:
            return redirect_map

    redirect_map = {}
    for r in Redirect.objects.filter(is_active=True).values_list("old_path", "new_path", "status_code"):
        redirect_map[r[0]] = (r[1], r[2])

    if cache.get("BACKEND"):
        from django.core.cache import cache as cache_backend

        cache_backend.set(cache_key, redirect_map, cache_ttl)

    return redirect_map


class RedirectMiddleware(MiddlewareMixin):
    """Before 404: if path matches a Redirect, return 301 (or configured status)."""

    def process_request(self, request):
        path = request.path
        path_with_slash = path if path.endswith("/") else path + "/"

        redirect_map = get_redirect_map()
        for candidate in (path, path_with_slash):
            if candidate in redirect_map:
                new_path, status_code = redirect_map[candidate]
                if status_code == 301:
                    return HttpResponsePermanentRedirect(new_path)
                return HttpResponseRedirect(new_path, status=status_code)
        return None
