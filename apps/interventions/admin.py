from django.contrib import admin

from apps.interventions.models import Intervention


@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ["client", "worker", "scheduled_at", "status"]
    list_filter = ["status", "scheduled_at"]
    search_fields = [
        "client__first_name",
        "client__last_name",
        "worker__user__first_name",
        "worker__user__last_name",
        "worker__user__username",
        "notes",
    ]
    date_hierarchy = "scheduled_at"
