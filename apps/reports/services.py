from dataclasses import dataclass
from typing import cast

from django.db import transaction
from django.utils import timezone

from apps.interventions.models import Intervention, InterventionStatus
from apps.notifications.services import send_alert_email
from apps.reports.models import AlertLevel, ClientWellbeing, InterventionReport


@dataclass(frozen=True)
class ReportInput:
    service_went_normally: bool | None
    client_seemed_well: ClientWellbeing
    comment: str = ""


def calculate_alert_level(data: ReportInput) -> AlertLevel:
    if data.client_seemed_well == ClientWellbeing.NOT_WELL:
        return cast(AlertLevel, AlertLevel.URGENT)
    if (
        data.client_seemed_well == ClientWellbeing.TO_MONITOR
        or data.service_went_normally is False
        or data.comment.strip()
    ):
        return cast(AlertLevel, AlertLevel.WATCH)
    return cast(AlertLevel, AlertLevel.NORMAL)


def build_alert_email(report: InterventionReport) -> tuple[str, str]:
    intervention = report.intervention
    subject = f"Alerte prestation - {intervention.client}"
    body = "\n".join(
        [
            f"Client: {intervention.client}",
            f"Intervenant: {intervention.worker}",
            f"Prestation: {intervention.scheduled_at:%d/%m/%Y %H:%M}",
            f"Niveau: {report.get_alert_level_display()}",
            "Prestation normale: "
            f"{'oui' if report.service_went_normally else 'non'}",
            f"État de la personne: {report.get_client_seemed_well_display()}",
            f"Commentaire: {report.comment or '-'}",
        ],
    )
    return subject, body


@transaction.atomic
def create_intervention_report(
    intervention: Intervention,
    data: ReportInput,
) -> InterventionReport:
    alert_level = calculate_alert_level(data)
    report = InterventionReport.objects.create(
        intervention=intervention,
        service_went_normally=data.service_went_normally,
        client_seemed_well=data.client_seemed_well,
        comment=data.comment.strip(),
        alert_level=alert_level,
    )
    intervention.status = InterventionStatus.COMPLETED
    intervention.save(update_fields=["status"])

    if alert_level != AlertLevel.NORMAL:
        subject, body = build_alert_email(report)
        if send_alert_email(subject, body):
            report.email_sent_at = timezone.now()
            report.save(update_fields=["email_sent_at"])

    return report
