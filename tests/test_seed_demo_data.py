import pytest
from django.contrib.auth.models import User
from django.core.management import call_command
from django.utils import timezone

from apps.clients.models import Client
from apps.interventions.models import Intervention
from apps.workers.models import Worker


@pytest.mark.django_db
def test_seed_demo_data_creates_demo_records_idempotently():
    call_command("seed_demo_data")
    call_command("seed_demo_data")

    assert Client.objects.count() == 2
    demo_users = User.objects.filter(
        username__in=["aide1@example.com", "aide2@example.com"],
    )
    assert demo_users.count() == 2
    assert Worker.objects.count() == 2
    assert Intervention.objects.count() == 6
    assert (
        Intervention.objects.filter(scheduled_at__date=timezone.localdate()).count()
        == 4
    )
    assert (
        Intervention.objects.filter(
            scheduled_at__date__lt=timezone.localdate(),
        ).count()
        == 2
    )

    for user in demo_users:
        assert user.is_staff is False
        assert user.is_superuser is False
        assert user.check_password("DemoPass123!")
