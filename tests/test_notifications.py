import pytest
from django.core import mail
from django.utils import timezone

from apps.notifications.services import send_intervention_report_alert
from apps.reports.models import AlertLevel, ClientWellbeing, InterventionReport


@pytest.fixture
def notification_settings(settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.DEFAULT_FROM_EMAIL = "alerts@example.com"
    settings.ALERT_RECIPIENT_EMAIL = "team@example.com"


def create_report(intervention, alert_level, comment=""):
    return InterventionReport.objects.create(
        intervention=intervention,
        service_went_normally=alert_level == AlertLevel.NORMAL,
        client_seemed_well=ClientWellbeing.WELL,
        alert_level=alert_level,
        comment=comment,
    )


@pytest.mark.django_db
def test_alert_email_is_not_sent_for_normal_report(notification_settings, intervention):
    report = create_report(intervention, AlertLevel.NORMAL, "Tout va bien")

    sent = send_intervention_report_alert(report)

    report.refresh_from_db()
    assert sent is False
    assert report.email_sent_at is None
    assert len(mail.outbox) == 0


@pytest.mark.parametrize("alert_level", [AlertLevel.WATCH, AlertLevel.URGENT])
@pytest.mark.django_db
def test_alert_email_is_sent_for_watch_or_urgent_report(
    notification_settings,
    intervention,
    alert_level,
):
    report = create_report(intervention, alert_level, "Fatigue inhabituelle")

    sent = send_intervention_report_alert(report)

    report.refresh_from_db()
    assert sent is True
    assert report.email_sent_at is not None
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["team@example.com"]
    assert "Alerte prestation" in mail.outbox[0].subject
    assert str(intervention.client) in mail.outbox[0].body
    assert str(intervention.worker) in mail.outbox[0].body
    scheduled_at = timezone.localtime(intervention.scheduled_at)
    assert scheduled_at.strftime("%d/%m/%Y %H:%M") in mail.outbox[0].body
    assert report.get_alert_level_display() in mail.outbox[0].body
    assert "Fatigue inhabituelle" in mail.outbox[0].body


@pytest.mark.django_db
def test_alert_email_is_not_sent_without_recipient(settings, intervention):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.ALERT_RECIPIENT_EMAIL = ""
    report = create_report(intervention, AlertLevel.WATCH, "À surveiller")

    sent = send_intervention_report_alert(report)

    report.refresh_from_db()
    assert sent is False
    assert report.email_sent_at is None
    assert len(mail.outbox) == 0
