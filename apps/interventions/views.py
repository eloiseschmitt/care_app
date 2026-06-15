from datetime import datetime, time, timedelta

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.utils import timezone

from apps.interventions.models import Intervention, InterventionStatus
from apps.workers.models import Worker


def _get_active_worker(user):
    try:
        return Worker.objects.get(user=user, is_active=True)
    except Worker.DoesNotExist as error:
        raise PermissionDenied("Accès réservé aux intervenants actifs.") from error


@login_required
def intervention_list(request):
    worker = _get_active_worker(request.user)
    interventions = (
        Intervention.objects.select_related("client", "worker", "worker__user")
        .filter(worker=worker, status=InterventionStatus.SCHEDULED)
        .order_by("scheduled_at")
    )
    return render(
        request,
        "interventions/intervention_list.html",
        {"interventions": interventions},
    )


@login_required
def worker_home(request):
    worker = _get_active_worker(request.user)
    today = timezone.localdate()
    today_start = timezone.make_aware(datetime.combine(today, time.min))
    tomorrow_start = today_start + timedelta(days=1)

    eligible_interventions = (
        Intervention.objects.select_related("client", "worker", "worker__user")
        .filter(
            worker=worker,
            status=InterventionStatus.SCHEDULED,
            report__isnull=True,
        )
        .order_by("scheduled_at")
    )
    todays_interventions = eligible_interventions.filter(
        scheduled_at__gte=today_start,
        scheduled_at__lt=tomorrow_start,
    )
    past_interventions_without_report = eligible_interventions.filter(
        scheduled_at__lt=today_start,
    )

    return render(
        request,
        "interventions/worker_home.html",
        {
            "todays_interventions": todays_interventions,
            "past_interventions_without_report": past_interventions_without_report,
        },
    )
