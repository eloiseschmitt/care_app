import pytest
from django.core import mail

from apps.reports.models import AlertLevel, InterventionReport
from apps.reports.services import (
    ReportInput,
    calculate_alert_level,
    create_intervention_report,
)


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (ReportInput(service_done=True, client_well=True), AlertLevel.NORMAL),
        (ReportInput(service_done=False, client_well=True), AlertLevel.WATCH),
        (
            ReportInput(service_done=True, client_well=True, comment="À revoir"),
            AlertLevel.WATCH,
        ),
        (ReportInput(service_done=True, client_well=False), AlertLevel.URGENT),
    ],
)
def test_calculate_alert_level(data, expected):
    assert calculate_alert_level(data) == expected


@pytest.mark.django_db
def test_create_normal_report_does_not_send_email(settings, intervention):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.ALERT_RECIPIENT_EMAIL = "team@example.com"

    report = create_intervention_report(
        intervention,
        ReportInput(service_done=True, client_well=True),
    )

    intervention.refresh_from_db()
    assert report.alert_level == AlertLevel.NORMAL
    assert report.email_sent is False
    assert intervention.is_completed is True
    assert len(mail.outbox) == 0


@pytest.mark.django_db
def test_create_alert_report_sends_email(settings, intervention):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.ALERT_RECIPIENT_EMAIL = "team@example.com"

    report = create_intervention_report(
        intervention,
        ReportInput(service_done=True, client_well=False, comment="Chute signalée"),
    )

    assert report.alert_level == AlertLevel.URGENT
    assert report.email_sent is True
    assert len(mail.outbox) == 1
    assert "Alerte prestation" in mail.outbox[0].subject
    assert "Chute signalée" in mail.outbox[0].body


@pytest.mark.django_db
def test_report_form_creates_report(client, user, intervention):
    client.login(username="worker", password="password")

    response = client.post(
        f"/reports/interventions/{intervention.id}/new/",
        {
            "service_done": "true",
            "client_well": "true",
            "comment": "",
        },
    )

    assert response.status_code == 302
    assert InterventionReport.objects.filter(intervention=intervention).exists()


@pytest.mark.django_db
def test_report_form_requires_login(client, intervention):
    response = client.get(f"/reports/interventions/{intervention.id}/new/")

    assert response.status_code == 302
    assert "/login/" in response["Location"]
