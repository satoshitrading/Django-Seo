from django.db import models


class Redirect(models.Model):
    old_path = models.CharField(max_length=500, db_index=True)
    new_path = models.CharField(max_length=500)
    status_code = models.PositiveSmallIntegerField(default=301)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["old_path"]
        indexes = [models.Index(fields=["old_path"]), models.Index(fields=["is_active"])]

    def __str__(self):
        return f"{self.old_path} → {self.new_path} ({self.status_code})"
