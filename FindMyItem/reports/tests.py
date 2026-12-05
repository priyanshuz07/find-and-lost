from io import BytesIO
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.test.utils import override_settings
from PIL import Image

from .models import Report


class FindMyItemTests(TestCase):
    def setUp(self):
        self.media_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_directory.cleanup)
        media_settings = override_settings(MEDIA_ROOT=self.media_directory.name)
        media_settings.enable()
        self.addCleanup(media_settings.disable)
        self.owner = User.objects.create_user(username="owner", password="StrongPass123!")
        self.other_user = User.objects.create_user(
            username="another", password="StrongPass123!"
        )
        self.report = Report.objects.create(
            owner=self.owner,
            kind=Report.Kind.LOST,
            title="Lost keys",
            description="A small key ring.",
            location="Student center",
            item_date="2026-04-21",
        )

    def make_png(self):
        image = Image.new("RGB", (2, 2), color="orange")
        content = BytesIO()
        image.save(content, format="PNG")
        return SimpleUploadedFile(
            "item.png", content.getvalue(), content_type="image/png"
        )

    def test_registration_login_and_logout(self):
        response = self.client.post(
            "/accounts/signup/",
            {
                "username": "newstudent",
                "email": "student@example.test",
                "password1": "A-strong-password-905!",
                "password2": "A-strong-password-905!",
            },
        )
        self.assertRedirects(response, "/")
        self.assertTrue(User.objects.filter(username="newstudent").exists())
        self.assertIn("_auth_user_id", self.client.session)
        self.assertIn("findmyitem_session", self.client.cookies)

        logout_response = self.client.post("/accounts/logout/")
        self.assertRedirects(logout_response, "/")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_create_report_with_valid_image(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            "/reports/create/found/",
            {
                "title": "Found umbrella",
                "description": "Black umbrella by the stairs.",
                "location": "Arts building",
                "item_date": "2026-04-22",
                "photo": self.make_png(),
            },
        )
        created = Report.objects.get(title="Found umbrella")
        self.assertRedirects(response, f"/reports/{created.pk}/")
        self.assertEqual(created.owner, self.owner)
        self.assertEqual(created.kind, Report.Kind.FOUND)
        self.assertTrue(created.photo.name.startswith("report_photos/"))

    def test_invalid_image_is_rejected(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            "/reports/create/lost/",
            {
                "title": "Broken upload",
                "description": "This is not an image.",
                "location": "Library",
                "item_date": "2026-04-22",
                "photo": SimpleUploadedFile(
                    "not-an-image.png", b"not an image", content_type="image/png"
                ),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Report.objects.filter(title="Broken upload").exists())
        self.assertIn("photo", response.context["form"].errors)

    def test_users_cannot_edit_delete_or_resolve_another_users_report(self):
        self.client.force_login(self.other_user)
        self.assertEqual(
            self.client.get(f"/reports/{self.report.pk}/edit/").status_code, 404
        )
        self.assertEqual(
            self.client.post(f"/reports/{self.report.pk}/edit/").status_code, 404
        )
        self.assertEqual(
            self.client.post(f"/reports/{self.report.pk}/delete/").status_code, 404
        )
        self.assertEqual(
            self.client.post(f"/reports/{self.report.pk}/resolve/").status_code, 404
        )
        self.report.refresh_from_db()
        self.assertFalse(self.report.is_resolved)

    def test_owner_can_edit_and_resolve_own_report(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            f"/reports/{self.report.pk}/edit/",
            {
                "title": "Updated keys",
                "description": "Updated details.",
                "location": "Main hall",
                "item_date": "2026-04-21",
            },
        )
        self.assertRedirects(response, f"/reports/{self.report.pk}/")
        self.client.post(f"/reports/{self.report.pk}/resolve/")
        self.report.refresh_from_db()
        self.assertEqual(self.report.title, "Updated keys")
        self.assertTrue(self.report.is_resolved)

    def test_search_matches_title_or_location(self):
        self.report.location = "East Gym"
        self.report.save()
        response = self.client.get("/reports/?q=East")
        self.assertContains(response, "Lost keys")
