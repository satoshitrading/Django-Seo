from django.contrib import admin
from django.utils.text import Truncator

from .models import Location, PageTemplate, SEOMetadata, Service


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "parent", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    raw_id_fields = ("parent",)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(PageTemplate)
class PageTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "key", "template_path", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "key", "template_path")


@admin.register(SEOMetadata)
class SEOMetadataAdmin(admin.ModelAdmin):
    list_display = ("meta_title", "truncated_description", "robots", "updated_at")
    list_filter = ("robots",)
    search_fields = ("meta_title", "meta_description")

    def truncated_description(self, obj):
        return Truncator(obj.meta_description).chars(60)

    truncated_description.short_description = "Meta description"
