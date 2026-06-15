from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.interventions.services import (
    get_active_worker_for_user,
    get_pending_interventions_for_worker,
    get_worker_home_interventions,
)


@login_required
def intervention_list(request):
    worker = get_active_worker_for_user(request.user)
    interventions = get_pending_interventions_for_worker(worker)
    return render(
        request,
        "interventions/intervention_list.html",
        {"interventions": interventions},
    )


@login_required
def worker_home(request):
    worker = get_active_worker_for_user(request.user)
    interventions = get_worker_home_interventions(worker)

    return render(
        request,
        "interventions/worker_home.html",
        {
            "todays_interventions": interventions.todays_interventions,
            "past_interventions_without_report": (
                interventions.past_interventions_without_report
            ),
        },
    )
