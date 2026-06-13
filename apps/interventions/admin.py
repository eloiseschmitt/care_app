from django.contrib import admin

from apps.interventions.models import Intervention


@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ["client", "worker", "scheduled_at", "title", "is_completed"]
    list_filter = ["is_completed", "scheduled_at"]
    search_fields = [
        "client__first_name",
        "client__last_name",
        "worker__user__first_name",
        "worker__user__last_name",
        "worker__user__username",
        "title",
    ]
    date_hierarchy = "scheduled_at"
