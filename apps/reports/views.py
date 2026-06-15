from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from apps.interventions.models import Intervention, InterventionStatus
from apps.reports.forms import InterventionReportForm
from apps.reports.models import InterventionReport
from apps.reports.services import ReportInput, create_intervention_report


@login_required
def create_report(request, intervention_id: int):
    intervention = get_object_or_404(
        Intervention.objects.select_related("client", "worker", "worker__user"),
        id=intervention_id,
        worker__user=request.user,
        worker__is_active=True,
    )
    existing_report = InterventionReport.objects.filter(
        intervention=intervention,
    ).first()
    if existing_report is not None:
        return render(
            request,
            "reports/report_already_exists.html",
            {"intervention": intervention, "report": existing_report},
        )
    if intervention.status != InterventionStatus.SCHEDULED:
        raise Http404("Cette intervention ne peut pas recevoir de compte rendu.")

    if request.method == "POST":
        form = InterventionReportForm(request.POST)
        if form.is_valid():
            create_intervention_report(
                intervention=intervention,
                data=ReportInput(
                    service_went_normally=form.cleaned_data["service_went_normally"],
                    client_seemed_well=form.cleaned_data["client_seemed_well"],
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
