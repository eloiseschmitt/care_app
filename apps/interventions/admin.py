from django.contrib import admin

from apps.interventions.models import Intervention


@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ["client", "worker", "scheduled_at", "status", "has_report"]
    list_filter = [
        "status",
        "scheduled_at",
        "client",
        "worker",
        "worker__is_active",
        "report__alert_level",
    ]
    search_fields = [
        "client__first_name",
        "client__last_name",
        "client__phone_number",
        "worker__user__first_name",
        "worker__user__last_name",
        "worker__user__username",
        "worker__user__email",
        "notes",
    ]
    date_hierarchy = "scheduled_at"
    ordering = ["-scheduled_at"]
    list_select_related = ["client", "worker", "worker__user"]

    @admin.display(boolean=True, description="Compte rendu")
    def has_report(self, obj):
        return hasattr(obj, "report")
