import pytest


@pytest.mark.django_db
def test_intervention_list_requires_login(client):
    response = client.get("/interventions/")

    assert response.status_code == 302
    assert "/login/" in response["Location"]


@pytest.mark.django_db
def test_intervention_list_shows_worker_interventions(client, user, intervention):
    client.login(username="worker", password="password")

    response = client.get("/interventions/")

    assert response.status_code == 200
    assert intervention.client.last_name.encode() in response.content
