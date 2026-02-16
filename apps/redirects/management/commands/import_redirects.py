"""
Import redirects from a CSV: old_path, new_path [, status_code].
status_code defaults to 301. Headers optional.
"""
import csv

from django.core.management.base import BaseCommand

from apps.redirects.models import Redirect


class Command(BaseCommand):
    help = "Import redirects from CSV (columns: old_path, new_path [, status_code])."

    def add_arguments(self, parser):
        parser.add_argument("csv_path", type=str, help="Path to CSV file")
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Only report what would be imported.",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete existing redirects before import (use with care).",
        )

    def handle(self, *args, **options):
        path = options["csv_path"]
        dry_run = options["dry_run"]
        clear = options["clear"]

        if clear and not dry_run:
            deleted, _ = Redirect.objects.all().delete()
            self.stdout.write(self.style.WARNING(f"Deleted {deleted} existing redirect(s)."))

        created = 0
        updated = 0
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                old_path = (row.get("old_path") or row.get("oldpath") or "").strip()
                new_path = (row.get("new_path") or row.get("newpath") or "").strip()
                if not old_path or not new_path:
                    continue
                status_code = 301
                if row.get("status_code"):
                    try:
                        status_code = int(row["status_code"])
                    except ValueError:
                        pass
                if dry_run:
                    created += 1
                    continue
                obj, was_created = Redirect.objects.update_or_create(
                    old_path=old_path,
                    defaults={"new_path": new_path, "status_code": status_code, "is_active": True},
                )
                if was_created:
                    created += 1
                else:
                    updated += 1

        if dry_run:
            self.stdout.write(self.style.SUCCESS(f"Would import {created} redirect(s)."))
        else:
            from django.core.cache import cache
            from django.conf import settings
            key = getattr(settings, "REDIRECT_CACHE_KEY", "redirects:map")
            cache.delete(key)
            self.stdout.write(self.style.SUCCESS(f"Created {created}, updated {updated} redirect(s)."))
