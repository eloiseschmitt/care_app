from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone

from apps.reports.models import AlertLevel, InterventionReport


def send_intervention_report_alert(report: InterventionReport) -> bool:
    if report.alert_level == AlertLevel.NORMAL or report.email_sent_at is not None:
        return False

    recipient = settings.ALERT_RECIPIENT_EMAIL
    if not recipient:
        return False

    intervention = report.intervention
    subject = f"Alerte prestation - {intervention.client}"
    body = render_to_string(
        "notifications/intervention_report_alert.txt",
        {"report": report, "intervention": intervention},
    )
    sent_count = send_mail(
        subject=subject,
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=False,
    )
    if sent_count <= 0:
        return False

    report.email_sent_at = timezone.now()
    report.save(update_fields=["email_sent_at"])
    return True
