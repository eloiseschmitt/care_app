from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.interventions.models import Intervention
from apps.reports.forms import InterventionReportForm
from apps.reports.services import ReportInput, create_intervention_report


@login_required
def create_report(request, intervention_id: int):
    intervention = get_object_or_404(
        Intervention.objects.select_related("client", "worker", "worker__user"),
        id=intervention_id,
        worker__user=request.user,
        is_completed=False,
    )

    if request.method == "POST":
        form = InterventionReportForm(request.POST)
        if form.is_valid():
            create_intervention_report(
                intervention=intervention,
                data=ReportInput(
                    service_done=form.cleaned_data["service_done"],
                    client_well=form.cleaned_data["client_well"],
                    comment=form.cleaned_data["comment"],
                ),
            )
            return redirect("report_thanks")
    else:
        form = InterventionReportForm()

    return render(
        request,
        "reports/report_form.html",
        {"form": form, "intervention": intervention},
    )


@login_required
def report_thanks(request):
    return render(request, "reports/report_thanks.html")
