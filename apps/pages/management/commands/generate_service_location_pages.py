"""
Generate or update ServiceLocationPage for all (Service × Location) combinations.
New pages get default template (if one exists) and are draft (is_indexable=False) until edited.
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.cms.models import Location, PageTemplate, Service
from apps.pages.models import ServiceLocationPage


class Command(BaseCommand):
    help = "Generate ServiceLocationPage for every active Service × Location combination."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Only report what would be created.",
        )
        parser.add_argument(
            "--default-template",
            type=str,
            default=None,
            help="PageTemplate key to assign to new pages (e.g. default).",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        template_key = options.get("default_template")
        default_template = None
        if template_key:
            default_template = PageTemplate.objects.filter(key=template_key, is_active=True).first()
            if not default_template:
                self.stderr.write(self.style.WARNING(f"Template key '{template_key}' not found or inactive; new pages will have no template."))

        services = list(Service.objects.filter(is_active=True).values_list("id", flat=True))
        locations = list(Location.objects.filter(is_active=True).values_list("id", flat=True))
        existing = set(
            ServiceLocationPage.objects.values_list("service_id", "location_id").distinct()
        )
        to_create = []
        for sid in services:
            for lid in locations:
                if (sid, lid) not in existing:
                    to_create.append(
                        ServiceLocationPage(
                            service_id=sid,
                            location_id=lid,
                            template=default_template,
                            is_indexable=False,
                            content_ready=False,
                        )
                    )

        if dry_run:
            self.stdout.write(self.style.SUCCESS(f"Would create {len(to_create)} page(s). Existing: {len(existing)}."))
            return

        with transaction.atomic():
            created = ServiceLocationPage.objects.bulk_create(to_create)
        self.stdout.write(self.style.SUCCESS(f"Created {len(created)} ServiceLocationPage(s)."))
