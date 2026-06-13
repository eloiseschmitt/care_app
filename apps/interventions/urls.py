from django.urls import path

from apps.interventions import views
from apps.reports.views import create_report

urlpatterns = [
    path("", views.intervention_list, name="intervention_list"),
    path("<int:intervention_id>/report/", create_report, name="create_report"),
]
