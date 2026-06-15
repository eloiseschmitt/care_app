from django.contrib import admin

from apps.reports.models import InterventionReport


@admin.register(InterventionReport)
class InterventionReportAdmin(admin.ModelAdmin):
    list_display = [
        "client",
        "worker",
        "intervention_date",
        "alert_level",
        "created_at",
        "email_sent_at",
    ]
    list_filter = ["alert_level", "created_at", "client_seemed_well"]
    search_fields = [
        "intervention__client__first_name",
        "intervention__client__last_name",
        "intervention__worker__user__email",
        "intervention__worker__user__first_name",
        "intervention__worker__user__last_name",
        "comment",
    ]
    readonly_fields = ["created_at", "email_sent_at"]
    date_hierarchy = "created_at"
    ordering = ["-created_at"]
    list_select_related = [
        "intervention",
        "intervention__client",
        "intervention__worker",
        "intervention__worker__user",
    ]

    @admin.display(description="Client", ordering="intervention__client__last_name")
    def client(self, obj):
        return obj.intervention.client

    @admin.display(
        description="Intervenant",
        ordering="intervention__worker__user__last_name",
    )
    def worker(self, obj):
        return obj.intervention.worker

    @admin.display(
        description="Date intervention",
        ordering="intervention__scheduled_at",
    )
    def intervention_date(self, obj):
        return obj.intervention.scheduled_at
