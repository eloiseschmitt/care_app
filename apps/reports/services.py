from dataclasses import dataclass
from typing import cast

from django.db import transaction

from apps.interventions.models import Intervention, InterventionStatus
from apps.notifications.services import send_intervention_report_alert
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
    ):
        return cast(AlertLevel, AlertLevel.WATCH)
    return cast(AlertLevel, AlertLevel.NORMAL)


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

    send_intervention_report_alert(report)

    return report
