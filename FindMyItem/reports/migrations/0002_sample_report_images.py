from django.db import migrations


SAMPLE_IMAGES = {
    "Navy blue backpack": "sample_reports/navy-backpack.png",
    "Wireless earbuds case": "sample_reports/wireless-earbuds.png",
    "Student ID card": "sample_reports/student-id.png",
    "Green water bottle": "sample_reports/green-water-bottle.png",
    "Calculus notebook": "sample_reports/calculus-notebook.png",
    "Set of silver keys": "sample_reports/silver-keys.png",
}


def add_sample_images(apps, schema_editor):
    Report = apps.get_model("reports", "Report")
    for title, image_path in SAMPLE_IMAGES.items():
        Report.objects.using(schema_editor.connection.alias).filter(
            owner__username="findmyitem_demo",
            title=title,
            photo="",
        ).update(photo=image_path)


def remove_sample_images(apps, schema_editor):
    Report = apps.get_model("reports", "Report")
    for title, image_path in SAMPLE_IMAGES.items():
        Report.objects.using(schema_editor.connection.alias).filter(
            owner__username="findmyitem_demo",
            title=title,
            photo=image_path,
        ).update(photo="")


class Migration(migrations.Migration):
    dependencies = [
        ("reports", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(add_sample_images, remove_sample_images),
    ]
