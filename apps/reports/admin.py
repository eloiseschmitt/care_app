from django.contrib import admin

from apps.reports.models import InterventionReport


@admin.register(InterventionReport)
class InterventionReportAdmin(admin.ModelAdmin):
    list_display = [
        "intervention",
        "alert_level",
        "service_went_normally",
        "client_seemed_well",
        "email_sent_at",
        "created_at",
    ]
    list_filter = ["alert_level", "client_seemed_well", "email_sent_at", "created_at"]
    search_fields = [
        "intervention__client__first_name",
        "intervention__client__last_name",
        "intervention__worker__user__first_name",
        "intervention__worker__user__last_name",
        "comment",
    ]
    readonly_fields = ["alert_level", "created_at", "email_sent_at"]
    date_hierarchy = "created_at"
