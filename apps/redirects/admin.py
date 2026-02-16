from django.contrib import admin
from django.core.cache import cache

from .models import Redirect


def invalidate_redirect_cache():
    from django.conf import settings

    key = getattr(settings, "REDIRECT_CACHE_KEY", "redirects:map")
    cache.delete(key)


@admin.register(Redirect)
class RedirectAdmin(admin.ModelAdmin):
    list_display = ("old_path", "new_path", "status_code", "is_active", "updated_at")
    list_filter = ("is_active", "status_code")
    search_fields = ("old_path", "new_path")

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        invalidate_redirect_cache()

    def delete_model(self, request, obj):
        super().delete_model(request, obj)
        invalidate_redirect_cache()
