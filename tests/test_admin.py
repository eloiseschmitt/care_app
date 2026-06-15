from apps.interventions.admin import InterventionAdmin
from apps.reports.admin import InterventionReportAdmin


def test_intervention_report_admin_configuration():
    assert InterventionReportAdmin.list_display == [
        "client",
        "worker",
        "intervention_date",
        "alert_level",
        "created_at",
        "email_sent_at",
    ]
    assert InterventionReportAdmin.list_filter == [
        "alert_level",
        "created_at",
        "client_seemed_well",
    ]
    assert InterventionReportAdmin.search_fields == [
        "intervention__client__first_name",
        "intervention__client__last_name",
        "intervention__worker__user__email",
        "intervention__worker__user__first_name",
        "intervention__worker__user__last_name",
        "comment",
    ]
    assert InterventionReportAdmin.readonly_fields == ["created_at", "email_sent_at"]
    assert InterventionReportAdmin.ordering == ["-created_at"]


def test_intervention_admin_has_useful_filters():
    assert InterventionAdmin.list_filter == [
        "status",
        "scheduled_at",
        "client",
        "worker",
        "worker__is_active",
        "report__alert_level",
    ]
