from django.contrib import admin
from django.contrib import messages

from apps.pages.models import ServiceLocationPage


@admin.register(ServiceLocationPage)
class ServiceLocationPageAdmin(admin.ModelAdmin):
    list_display = (
        "service_slug",
        "location_slug",
        "template_key",
        "is_indexable",
        "content_ready",
        "updated_at",
    )
    list_filter = ("is_indexable", "content_ready", "template")
    search_fields = ("service__name", "service__slug", "location__name", "location__slug")
    raw_id_fields = ("service", "location", "seo")
    autocomplete_fields = ("template",)

    def service_slug(self, obj):
        return obj.service.slug if obj.service_id else "—"

    service_slug.short_description = "Service"

    def location_slug(self, obj):
        return obj.location.slug if obj.location_id else "—"

    location_slug.short_description = "Location"

    def template_key(self, obj):
        return obj.template.key if obj.template else "default"

    template_key.short_description = "Template"

    @admin.action(description="Mark as indexable")
    def mark_indexable(self, request, queryset):
        updated = queryset.update(is_indexable=True)
        self.message_user(request, f"{updated} page(s) marked as indexable.", messages.SUCCESS)

    @admin.action(description="Mark as noindex")
    def mark_noindex(self, request, queryset):
        updated = queryset.update(is_indexable=False)
        self.message_user(request, f"{updated} page(s) marked as noindex.", messages.SUCCESS)

    actions = [mark_indexable, mark_noindex]
