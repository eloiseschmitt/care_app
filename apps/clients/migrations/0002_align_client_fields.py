from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("clients", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="client",
            old_name="phone",
            new_name="phone_number",
        ),
        migrations.AddField(
            model_name="client",
            name="notes",
            field=models.TextField(blank=True),
        ),
        migrations.AlterField(
            model_name="client",
            name="address",
            field=models.TextField(),
        ),
        migrations.AlterModelOptions(
            name="client",
            options={
                "ordering": ["last_name", "first_name"],
                "verbose_name": "client",
                "verbose_name_plural": "clients",
            },
        ),
    ]
