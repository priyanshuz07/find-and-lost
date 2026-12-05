import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def create_sample_reports(apps, schema_editor):
    Report = apps.get_model("reports", "Report")
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    user, _ = User.objects.using(schema_editor.connection.alias).get_or_create(
        username="findmyitem_demo",
        defaults={"email": "demo@findmyitem.local", "password": "!"},
    )
    samples = [
        ("lost", "Navy blue backpack", "Canvas backpack with a silver keychain.", "Central Library", "2026-04-12"),
        ("found", "Wireless earbuds case", "White charging case found near the lecture rooms.", "Science Block, Room 204", "2026-04-14"),
        ("lost", "Student ID card", "Name on the card: Maya Patel. Please return it to its owner.", "North Cafeteria", "2026-04-15"),
        ("found", "Green water bottle", "Reusable bottle with a small mountain sticker.", "Campus Gym", "2026-04-17"),
        ("lost", "Calculus notebook", "Blue spiral notebook with handwritten class notes.", "Engineering Building", "2026-04-18"),
        ("found", "Set of silver keys", "Three keys on a red fabric key ring.", "South Parking Lot", "2026-04-20"),
    ]
    for kind, title, description, location, item_date in samples:
        Report.objects.using(schema_editor.connection.alias).get_or_create(
            owner_id=user.pk,
            title=title,
            defaults={
                "kind": kind,
                "description": description,
                "location": location,
                "item_date": item_date,
            },
        )


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Report",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kind", models.CharField(choices=[("lost", "Lost"), ("found", "Found")], max_length=5)),
                ("title", models.CharField(max_length=120)),
                ("description", models.TextField()),
                ("location", models.CharField(max_length=160)),
                ("item_date", models.DateField()),
                ("photo", models.ImageField(blank=True, upload_to="report_photos/", validators=[django.core.validators.FileExtensionValidator(["jpg", "jpeg", "png", "webp"])])),
                ("is_resolved", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("owner", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="item_reports", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.RunPython(create_sample_reports, migrations.RunPython.noop),
    ]
