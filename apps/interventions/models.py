from django.db import models

from apps.clients.models import Client
from apps.workers.models import Worker


class InterventionStatus(models.TextChoices):
    SCHEDULED = "scheduled", "Planifiée"
    COMPLETED = "completed", "Terminée"
    CANCELED = "canceled", "Annulée"


class Intervention(models.Model):
    client = models.ForeignKey(
        Client, on_delete=models.PROTECT, related_name="interventions"
    )
    worker = models.ForeignKey(
        Worker, on_delete=models.PROTECT, related_name="interventions"
    )
    scheduled_at = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=InterventionStatus.choices,
        default=InterventionStatus.SCHEDULED,
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-scheduled_at"]
        verbose_name = "intervention"
        verbose_name_plural = "interventions"

    def __str__(self) -> str:
        return f"{self.client} - {self.scheduled_at:%d/%m/%Y %H:%M}"
