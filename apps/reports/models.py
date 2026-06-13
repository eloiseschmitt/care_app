from django.db import models

from apps.interventions.models import Intervention


class AlertLevel(models.TextChoices):
    NORMAL = "normal", "Normal"
    WATCH = "watch", "À surveiller"
    URGENT = "urgent", "Urgent"


class InterventionReport(models.Model):
    intervention = models.OneToOneField(
        Intervention,
        on_delete=models.PROTECT,
        related_name="report",
    )
    service_done = models.BooleanField()
    client_well = models.BooleanField()
    alert_level = models.CharField(
        max_length=20,
        choices=AlertLevel.choices,
        default=AlertLevel.NORMAL,
    )
    comment = models.TextField(blank=True)
    email_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Compte rendu {self.intervention} ({self.get_alert_level_display()})"
