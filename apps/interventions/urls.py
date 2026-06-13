from django.urls import path

from apps.interventions import views

urlpatterns = [
    path("", views.intervention_list, name="intervention_list"),
]
