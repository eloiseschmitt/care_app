from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.interventions.models import Intervention, InterventionStatus


@login_required
def intervention_list(request):
    interventions = (
        Intervention.objects.select_related("client", "worker", "worker__user")
        .filter(worker__user=request.user, status=InterventionStatus.SCHEDULED)
        .order_by("scheduled_at")
    )
    return render(
        request,
        "interventions/intervention_list.html",
        {"interventions": interventions},
    )
