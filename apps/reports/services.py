from dataclasses import dataclass
from typing import cast

from django.db import transaction

from apps.interventions.models import Intervention
from apps.notifications.services import send_alert_email
from apps.reports.models import AlertLevel, InterventionReport


@dataclass(frozen=True)
class ReportInput:
    service_done: bool
    client_well: bool
    comment: str = ""


def calculate_alert_level(data: ReportInput) -> AlertLevel:
    if not data.client_well:
        return cast(AlertLevel, AlertLevel.URGENT)
    if not data.service_done or data.comment.strip():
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
            f"Prestation effectuée: {'oui' if report.service_done else 'non'}",
            f"Personne en forme: {'oui' if report.client_well else 'non'}",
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
        service_done=data.service_done,
        client_well=data.client_well,
        comment=data.comment.strip(),
        alert_level=alert_level,
    )
    intervention.is_completed = True
    intervention.save(update_fields=["is_completed"])

    if alert_level != AlertLevel.NORMAL:
        subject, body = build_alert_email(report)
        report.email_sent = send_alert_email(subject, body)
        report.save(update_fields=["email_sent"])

    return report
