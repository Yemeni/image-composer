import base64
import io

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from PIL import Image

from wagtail.models import Site

from composer.models import ImageComposition
from home.models import HomePage


class AssetComposerViewTests(TestCase):
    def setUp(self):
        super().setUp()
        User = get_user_model()
        self.user = User.objects.create_superuser("admin", "admin@example.com", "password")
        self.client.force_login(self.user)

        root_page = Site.objects.get(is_default_site=True).root_page
        self.home_page = HomePage(title="Composer Home", slug="composer-home")
        root_page.add_child(instance=self.home_page)
        self.home_page.save_revision().publish()

    def _make_image_file(self, color=(255, 0, 0), size=(100, 80)):
        image = Image.new("RGB", size, color)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return SimpleUploadedFile("test.png", buffer.getvalue(), content_type="image/png")

    def test_upload_and_save_composition(self):
        upload_url = reverse("asset_composer_upload")
        response = self.client.post(upload_url, {"image": self._make_image_file()})
        self.assertEqual(response.status_code, 200)
        upload_data = response.json()
        self.assertIn("id", upload_data)

        generated_image = Image.new("RGB", (100, 80), "blue")
        buffer = io.BytesIO()
        generated_image.save(buffer, format="PNG")
        buffer.seek(0)
        payload = {
            "source_image": upload_data["id"],
            "generated_image": "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii"),
            "width": 40,
            "height": 30,
            "pos_x": 10,
            "pos_y": 5,
            "canvas_width": 100,
            "canvas_height": 80,
        }

        save_url = reverse("asset_composer_save", args=[self.home_page.pk])
        response = self.client.post(save_url, data=payload, content_type="application/json")
        self.assertEqual(response.status_code, 201, response.content)
        data = response.json()
        self.assertIn("id", data)
        self.assertEqual(data["width"], payload["width"])

        compositions = ImageComposition.objects.filter(page=self.home_page)
        self.assertEqual(compositions.count(), 1)
        composition = compositions.first()
        self.assertIsNotNone(composition.generated_image)
        self.assertEqual(composition.width, payload["width"])
        self.assertEqual(composition.position_x, payload["pos_x"])

    def test_image_details_returns_metadata(self):
        upload_url = reverse("asset_composer_upload")
        response = self.client.post(upload_url, {"image": self._make_image_file()})
        self.assertEqual(response.status_code, 200)
        image_id = response.json()["id"]

        detail_url = reverse("asset_composer_image", args=[image_id])
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["id"], image_id)
        self.assertIn("file_url", data)
        self.assertEqual(data["width"], 100)
        self.assertEqual(data["height"], 80)
