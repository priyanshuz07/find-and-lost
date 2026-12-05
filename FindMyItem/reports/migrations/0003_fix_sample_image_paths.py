from django.db import migrations


SAMPLE_IMAGES = {
    "Navy blue backpack": "navy-backpack.png",
    "Wireless earbuds case": "wireless-earbuds.png",
    "Student ID card": "student-id.png",
    "Green water bottle": "green-water-bottle.png",
    "Calculus notebook": "calculus-notebook.png",
    "Set of silver keys": "silver-keys.png",
}


def fix_sample_image_paths(apps, schema_editor):
    Report = apps.get_model("reports", "Report")
    for title, filename in SAMPLE_IMAGES.items():
        Report.objects.using(schema_editor.connection.alias).filter(
            owner__username="findmyitem_demo",
            title=title,
            photo=f"sample_reports/{filename}",
        ).update(photo=f"report_photos/sample_reports/{filename}")


def restore_sample_image_paths(apps, schema_editor):
    Report = apps.get_model("reports", "Report")
    for title, filename in SAMPLE_IMAGES.items():
        Report.objects.using(schema_editor.connection.alias).filter(
            owner__username="findmyitem_demo",
            title=title,
            photo=f"report_photos/sample_reports/{filename}",
        ).update(photo=f"sample_reports/{filename}")


class Migration(migrations.Migration):
    dependencies = [
        ("reports", "0002_sample_report_images"),
    ]

    operations = [
        migrations.RunPython(fix_sample_image_paths, restore_sample_image_paths),
    ]
