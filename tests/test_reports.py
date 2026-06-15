import pytest
from django.contrib.auth.models import User
from django.core import mail
from django.utils import timezone

from apps.clients.models import Client
from apps.interventions.models import Intervention, InterventionStatus
from apps.reports.forms import InterventionReportForm
from apps.reports.models import AlertLevel, ClientWellbeing, InterventionReport
from apps.reports.services import (
    ReportInput,
    calculate_alert_level,
    create_intervention_report,
)
from apps.workers.models import Worker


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


def test_intervention_report_form_is_mobile_first_and_simple():
    form = InterventionReportForm()

    assert list(form.fields) == [
        "service_went_normally",
        "client_seemed_well",
        "comment",
    ]
    assert "alert_level" not in form.fields
    assert "email_sent_at" not in form.fields
    assert form.fields["service_went_normally"].label == (
        "La prestation s’est-elle passée normalement ?"
    )
    assert form.fields["client_seemed_well"].label == (
        "La personne vous a-t-elle semblé en forme ?"
    )
    assert form.fields["comment"].label == "Commentaire à nous remonter ?"
    assert form.fields["comment"].required is False
    assert form.fields["service_went_normally"].widget.__class__.__name__ == (
        "RadioSelect"
    )
    assert form.fields["client_seemed_well"].widget.__class__.__name__ == (
        "RadioSelect"
    )
    assert form.fields["comment"].widget.__class__.__name__ == "Textarea"
    assert list(form.fields["client_seemed_well"].choices) == [
        (ClientWellbeing.WELL, "Oui"),
        (ClientWellbeing.TO_MONITOR, "À surveiller"),
        (ClientWellbeing.NOT_WELL, "Non"),
    ]


@pytest.mark.django_db
def test_report_form_creates_report(client, user, intervention):
    client.login(username="worker", password="password")

    response = client.post(
        f"/interventions/{intervention.id}/report/",
        {
            "service_went_normally": "true",
            "client_seemed_well": ClientWellbeing.WELL,
            "comment": "",
        },
    )

    assert response.status_code == 302
    assert InterventionReport.objects.filter(intervention=intervention).exists()


@pytest.mark.django_db
def test_report_view_calls_report_service(client, user, intervention, monkeypatch):
    client.login(username="worker", password="password")
    service_call = {}

    def fake_create_intervention_report(intervention, data):
        service_call["intervention"] = intervention
        service_call["data"] = data
        return None

    monkeypatch.setattr(
        "apps.reports.views.create_intervention_report",
        fake_create_intervention_report,
    )

    response = client.post(
        f"/interventions/{intervention.id}/report/",
        {
            "service_went_normally": "false",
            "client_seemed_well": ClientWellbeing.TO_MONITOR,
            "comment": "Fatigue inhabituelle",
        },
    )

    assert response.status_code == 302
    assert response["Location"] == "/reports/thanks/"
    assert service_call["intervention"] == intervention
    assert service_call["data"] == ReportInput(
        service_went_normally=False,
        client_seemed_well=ClientWellbeing.TO_MONITOR,
        comment="Fatigue inhabituelle",
    )


@pytest.mark.django_db
def test_report_form_requires_login(client, intervention):
    response = client.get(f"/interventions/{intervention.id}/report/")

    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


@pytest.mark.django_db
def test_report_form_rejects_unassigned_intervention(client, user):
    other_user = User.objects.create_user(username="other", password="password")
    other_worker = Worker.objects.create(user=other_user)
    client_record = Client.objects.create(
        first_name="Jeanne",
        last_name="Dupont",
        address="2 rue de Lyon",
    )
    intervention = Intervention.objects.create(
        client=client_record,
        worker=other_worker,
        scheduled_at=timezone.now(),
    )
    client.login(username="worker", password="password")

    response = client.get(f"/interventions/{intervention.id}/report/")

    assert response.status_code == 404


@pytest.mark.django_db
def test_report_form_rejects_non_scheduled_intervention(client, user, intervention):
    intervention.status = InterventionStatus.CANCELED
    intervention.save(update_fields=["status"])
    client.login(username="worker", password="password")

    response = client.get(f"/interventions/{intervention.id}/report/")

    assert response.status_code == 404


@pytest.mark.django_db
def test_report_form_shows_existing_report_without_duplicate(
    client,
    user,
    intervention,
):
    InterventionReport.objects.create(
        intervention=intervention,
        service_went_normally=True,
        client_seemed_well=ClientWellbeing.WELL,
        alert_level=AlertLevel.NORMAL,
    )
    client.login(username="worker", password="password")

    response = client.post(
        f"/interventions/{intervention.id}/report/",
        {
            "service_went_normally": "false",
            "client_seemed_well": ClientWellbeing.NOT_WELL,
            "comment": "Tentative doublon",
        },
    )

    assert response.status_code == 200
    assert "Compte rendu déjà rempli".encode() in response.content
    assert InterventionReport.objects.filter(intervention=intervention).count() == 1
