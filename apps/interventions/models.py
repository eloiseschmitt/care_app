from django.db import models

from apps.clients.models import Client
from apps.workers.models import Worker


class Intervention(models.Model):
    client = models.ForeignKey(
        Client, on_delete=models.PROTECT, related_name="interventions"
    )
    worker = models.ForeignKey(
        Worker, on_delete=models.PROTECT, related_name="interventions"
    )
    scheduled_at = models.DateTimeField()
    title = models.CharField(max_length=150, default="Prestation à domicile")
    notes = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-scheduled_at"]

    def __str__(self) -> str:
        return f"{self.client} - {self.scheduled_at:%d/%m/%Y %H:%M}"
