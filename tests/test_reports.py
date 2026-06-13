import pytest
from django.core import mail

from apps.interventions.models import InterventionStatus
from apps.reports.models import AlertLevel, ClientWellbeing, InterventionReport
from apps.reports.services import (
    ReportInput,
    calculate_alert_level,
    create_intervention_report,
)


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (
            ReportInput(
                service_went_normally=True,
                client_seemed_well=ClientWellbeing.WELL,
            ),
            AlertLevel.NORMAL,
        ),
        (
            ReportInput(
                service_went_normally=False,
                client_seemed_well=ClientWellbeing.WELL,
            ),
            AlertLevel.WATCH,
        ),
        (
            ReportInput(
                service_went_normally=True,
                client_seemed_well=ClientWellbeing.WELL,
                comment="À revoir",
            ),
            AlertLevel.NORMAL,
        ),
        (
            ReportInput(
                service_went_normally=True,
                client_seemed_well=ClientWellbeing.TO_MONITOR,
            ),
            AlertLevel.WATCH,
        ),
        (
            ReportInput(
                service_went_normally=True,
                client_seemed_well=ClientWellbeing.NOT_WELL,
            ),
            AlertLevel.URGENT,
        ),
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
        ReportInput(
            service_went_normally=True,
            client_seemed_well=ClientWellbeing.WELL,
        ),
    )

    intervention.refresh_from_db()
    assert report.alert_level == AlertLevel.NORMAL
    assert report.email_sent_at is None
    assert intervention.status == InterventionStatus.COMPLETED
    assert len(mail.outbox) == 0


@pytest.mark.parametrize(
    ("data", "expected_alert_level"),
    [
        (
            ReportInput(
                service_went_normally=False,
                client_seemed_well=ClientWellbeing.WELL,
                comment="Prestation écourtée",
            ),
            AlertLevel.WATCH,
        ),
        (
            ReportInput(
                service_went_normally=True,
                client_seemed_well=ClientWellbeing.TO_MONITOR,
                comment="Fatigue inhabituelle",
            ),
            AlertLevel.WATCH,
        ),
        (
            ReportInput(
                service_went_normally=False,
                client_seemed_well=ClientWellbeing.NOT_WELL,
                comment="Chute signalée",
            ),
            AlertLevel.URGENT,
        ),
    ],
)
@pytest.mark.django_db
def test_create_alert_report_sends_email(
    settings,
    intervention,
    data,
    expected_alert_level,
):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.ALERT_RECIPIENT_EMAIL = "team@example.com"

    report = create_intervention_report(intervention, data)

    assert report.alert_level == expected_alert_level
    assert report.email_sent_at is not None
    assert len(mail.outbox) == 1
    assert "Alerte prestation" in mail.outbox[0].subject
    assert data.comment in mail.outbox[0].body


@pytest.mark.django_db
def test_report_form_creates_report(client, user, intervention):
    client.login(username="worker", password="password")

    response = client.post(
        f"/reports/interventions/{intervention.id}/new/",
        {
            "service_went_normally": "true",
            "client_seemed_well": ClientWellbeing.WELL,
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
