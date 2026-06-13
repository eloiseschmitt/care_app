from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("workers", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="worker",
            old_name="phone",
            new_name="phone_number",
        ),
        migrations.AlterModelOptions(
            name="worker",
            options={
                "ordering": ["user__last_name", "user__first_name", "user__username"],
                "verbose_name": "worker",
                "verbose_name_plural": "workers",
            },
        ),
    ]
