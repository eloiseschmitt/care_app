from django.db import models

from apps.interventions.models import Intervention


class AlertLevel(models.TextChoices):
    NORMAL = "NORMAL", "Normal"
    WATCH = "WATCH", "À surveiller"
    URGENT = "URGENT", "Urgent"


class ClientWellbeing(models.TextChoices):
    WELL = "WELL", "Va bien"
    TO_MONITOR = "TO_MONITOR", "À surveiller"
    NOT_WELL = "NOT_WELL", "Ne va pas bien"


class InterventionReport(models.Model):
    intervention = models.OneToOneField(
        Intervention,
        on_delete=models.PROTECT,
        related_name="report",
    )
    service_went_normally = models.BooleanField(null=True, blank=True)
    client_seemed_well = models.CharField(
        max_length=20,
        choices=ClientWellbeing.choices,
        default=ClientWellbeing.WELL,
    )
    comment = models.TextField(blank=True)
    alert_level = models.CharField(
        max_length=20,
        choices=AlertLevel.choices,
        default=AlertLevel.NORMAL,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    email_sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "intervention report"
        verbose_name_plural = "intervention reports"

    def __str__(self) -> str:
        return f"Compte rendu {self.intervention} ({self.get_alert_level_display()})"
