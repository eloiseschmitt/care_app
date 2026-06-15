from dataclasses import dataclass
from datetime import datetime, time, timedelta

from django.core.exceptions import PermissionDenied
from django.db.models import QuerySet
from django.utils import timezone

from apps.interventions.models import Intervention, InterventionStatus
from apps.workers.models import Worker


@dataclass(frozen=True)
class WorkerHomeInterventions:
    todays_interventions: QuerySet[Intervention]
    past_interventions_without_report: QuerySet[Intervention]


def get_active_worker_for_user(user) -> Worker:
    try:
        return Worker.objects.get(user=user, is_active=True)
    except Worker.DoesNotExist as error:
        raise PermissionDenied("Accès réservé aux intervenants actifs.") from error


def get_pending_interventions_for_worker(worker: Worker) -> QuerySet[Intervention]:
    return (
        Intervention.objects.select_related("client", "worker", "worker__user")
        .filter(worker=worker, status=InterventionStatus.SCHEDULED)
        .order_by("scheduled_at")
    )


def get_worker_home_interventions(worker: Worker) -> WorkerHomeInterventions:
    today = timezone.localdate()
    today_start = timezone.make_aware(datetime.combine(today, time.min))
    tomorrow_start = today_start + timedelta(days=1)

    eligible_interventions = get_pending_interventions_for_worker(worker).filter(
        report__isnull=True,
    )
    return WorkerHomeInterventions(
        todays_interventions=eligible_interventions.filter(
            scheduled_at__gte=today_start,
            scheduled_at__lt=tomorrow_start,
        ),
        past_interventions_without_report=eligible_interventions.filter(
            scheduled_at__lt=today_start,
        ),
    )
