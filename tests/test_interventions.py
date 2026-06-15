from datetime import timedelta

import pytest
from django.utils import timezone

from apps.clients.models import Client as ClientModel
from apps.interventions.models import Intervention
from apps.interventions.services import get_worker_home_interventions
from apps.reports.models import AlertLevel, ClientWellbeing, InterventionReport


@pytest.mark.django_db
def test_intervention_list_requires_login(client):
    response = client.get("/interventions/")

    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


@pytest.mark.django_db
def test_intervention_list_shows_worker_interventions(client, user, intervention):
    client.login(username="worker", password="password")

    response = client.get("/interventions/")

    assert response.status_code == 200
    assert intervention.client.last_name.encode() in response.content


@pytest.mark.django_db
def test_worker_home_requires_login(client):
    response = client.get("/app/")

    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


@pytest.mark.django_db
def test_worker_home_requires_active_worker(client, user, worker):
    worker.is_active = False
    worker.save(update_fields=["is_active"])
    client.login(username="worker", password="password")

    response = client.get("/app/")

    assert response.status_code == 403


@pytest.mark.django_db
def test_worker_home_lists_eligible_interventions(client, user, worker):
    client_record = ClientModel.objects.create(
        first_name="Alice",
        last_name="Martin",
        address="1 rue de Paris",
    )
    now = timezone.now()
    today_intervention = Intervention.objects.create(
        client=client_record,
        worker=worker,
        scheduled_at=now,
    )
    past_intervention = Intervention.objects.create(
        client=client_record,
        worker=worker,
        scheduled_at=now - timedelta(days=1),
    )
    future_intervention = Intervention.objects.create(
        client=client_record,
        worker=worker,
        scheduled_at=now + timedelta(days=1),
    )
    reported_intervention = Intervention.objects.create(
        client=client_record,
        worker=worker,
        scheduled_at=now,
    )
    InterventionReport.objects.create(
        intervention=reported_intervention,
        service_went_normally=True,
        client_seemed_well=ClientWellbeing.WELL,
        alert_level=AlertLevel.NORMAL,
    )
    client.login(username="worker", password="password")

    response = client.get("/app/")

    assert response.status_code == 200
    assert (
        f"/interventions/{today_intervention.id}/report/".encode() in response.content
    )
    assert f"/interventions/{past_intervention.id}/report/".encode() in response.content
    assert (
        f"/interventions/{future_intervention.id}/report/".encode()
        not in response.content
    )
    assert (
        f"/interventions/{reported_intervention.id}/report/".encode()
        not in response.content
    )
    assert response.content.count(b"Remplir le compte rendu") == 2


@pytest.mark.django_db
def test_worker_home_interventions_service_groups_eligible_records(worker):
    client_record = ClientModel.objects.create(
        first_name="Alice",
        last_name="Martin",
        address="1 rue de Paris",
    )
    now = timezone.now()
    today_intervention = Intervention.objects.create(
        client=client_record,
        worker=worker,
        scheduled_at=now,
    )
    past_intervention = Intervention.objects.create(
        client=client_record,
        worker=worker,
        scheduled_at=now - timedelta(days=1),
    )
    reported_intervention = Intervention.objects.create(
        client=client_record,
        worker=worker,
        scheduled_at=now,
    )
    InterventionReport.objects.create(
        intervention=reported_intervention,
        service_went_normally=True,
        client_seemed_well=ClientWellbeing.WELL,
        alert_level=AlertLevel.NORMAL,
    )

    grouped_interventions = get_worker_home_interventions(worker)

    assert list(grouped_interventions.todays_interventions) == [today_intervention]
    assert list(grouped_interventions.past_interventions_without_report) == [
        past_intervention
    ]
