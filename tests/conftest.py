import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from apps.clients.models import Client
from apps.interventions.models import Intervention
from apps.workers.models import Worker


@pytest.fixture
def user(db):
    return User.objects.create_user(username="worker", password="password")


@pytest.fixture
def worker(user):
    return Worker.objects.create(user=user)


@pytest.fixture
def client_record(db):
    return Client.objects.create(
        first_name="Alice",
        last_name="Martin",
        address="1 rue de Paris",
    )


@pytest.fixture
def intervention(client_record, worker):
    return Intervention.objects.create(
        client=client_record,
        worker=worker,
        scheduled_at=timezone.now(),
    )
