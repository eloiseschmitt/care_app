from django.db import migrations, models


def migrate_report_values(apps, schema_editor):
    report_model = apps.get_model("reports", "InterventionReport")
    report_model.objects.filter(alert_level="normal").update(alert_level="NORMAL")
    report_model.objects.filter(alert_level="watch").update(alert_level="WATCH")
    report_model.objects.filter(alert_level="urgent").update(alert_level="URGENT")
    report_model.objects.filter(client_well=False).update(
        client_seemed_well="NOT_WELL"
    )
    for report in report_model.objects.filter(email_sent=True):
        report.email_sent_at = report.created_at
        report.save(update_fields=["email_sent_at"])


class Migration(migrations.Migration):
    dependencies = [
        ("reports", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="interventionreport",
            old_name="service_done",
            new_name="service_went_normally",
        ),
        migrations.AddField(
            model_name="interventionreport",
            name="client_seemed_well",
            field=models.CharField(
                choices=[
                    ("WELL", "Va bien"),
                    ("TO_MONITOR", "À surveiller"),
                    ("NOT_WELL", "Ne va pas bien"),
                ],
                default="WELL",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="interventionreport",
            name="email_sent_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(migrate_report_values, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="interventionreport",
            name="client_well",
        ),
        migrations.RemoveField(
            model_name="interventionreport",
            name="email_sent",
        ),
        migrations.AlterField(
            model_name="interventionreport",
            name="alert_level",
            field=models.CharField(
                choices=[
                    ("NORMAL", "Normal"),
                    ("WATCH", "À surveiller"),
                    ("URGENT", "Urgent"),
                ],
                default="NORMAL",
                max_length=20,
            ),
        ),
        migrations.AlterField(
            model_name="interventionreport",
            name="service_went_normally",
            field=models.BooleanField(blank=True, null=True),
        ),
        migrations.AlterModelOptions(
            name="interventionreport",
            options={
                "ordering": ["-created_at"],
                "verbose_name": "intervention report",
                "verbose_name_plural": "intervention reports",
            },
        ),
    ]
