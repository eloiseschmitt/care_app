# Generated manually for the POC.

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("interventions", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="InterventionReport",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("service_done", models.BooleanField()),
                ("client_well", models.BooleanField()),
                (
                    "alert_level",
                    models.CharField(
                        choices=[
                            ("normal", "Normal"),
                            ("watch", "À surveiller"),
                            ("urgent", "Urgent"),
                        ],
                        default="normal",
                        max_length=20,
                    ),
                ),
                ("comment", models.TextField(blank=True)),
                ("email_sent", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "intervention",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="report",
                        to="interventions.intervention",
                    ),
                ),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
