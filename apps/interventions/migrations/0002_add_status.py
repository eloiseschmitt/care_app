from django.db import migrations, models


def copy_completion_to_status(apps, schema_editor):
    intervention_model = apps.get_model("interventions", "Intervention")
    intervention_model.objects.filter(is_completed=True).update(status="completed")


class Migration(migrations.Migration):
    dependencies = [
        ("interventions", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="intervention",
            name="status",
            field=models.CharField(
                choices=[
                    ("scheduled", "Planifiée"),
                    ("completed", "Terminée"),
                    ("canceled", "Annulée"),
                ],
                default="scheduled",
                max_length=20,
            ),
        ),
        migrations.RunPython(copy_completion_to_status, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="intervention",
            name="is_completed",
        ),
        migrations.RemoveField(
            model_name="intervention",
            name="title",
        ),
        migrations.AlterModelOptions(
            name="intervention",
            options={
                "ordering": ["-scheduled_at"],
                "verbose_name": "intervention",
                "verbose_name_plural": "interventions",
            },
        ),
    ]
