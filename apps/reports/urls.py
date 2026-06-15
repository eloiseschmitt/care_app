from django.urls import path

from apps.reports import views

urlpatterns = [
    path(
        "interventions/<int:intervention_id>/new/",
        views.create_report,
        name="legacy_create_report",
    ),
    path("thanks/", views.report_thanks, name="report_thanks"),
]
