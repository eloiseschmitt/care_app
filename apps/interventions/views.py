from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.interventions.models import Intervention


@login_required
def intervention_list(request):
    interventions = (
        Intervention.objects.select_related("client", "worker", "worker__user")
        .filter(worker__user=request.user, is_completed=False)
        .order_by("scheduled_at")
    )
    return render(
        request,
        "interventions/intervention_list.html",
        {"interventions": interventions},
    )
