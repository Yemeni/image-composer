from __future__ import annotations

import base64

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile

from wagtail.models import Page
from wagtail.test.utils import WagtailPageTests

from home.models import HomePage
from composer.models import ImageComposition, ImageCompositionForm


PNG_DATA = (
    b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
)
DATA_URL = "data:image/png;base64," + PNG_DATA.decode("ascii")


class ImageCompositionFormTests(WagtailPageTests):
    def setUp(self):
        super().setUp()
        root = Page.get_first_root_node()
        self.home_page = HomePage(title="Composer")
        root.add_child(instance=self.home_page)
        self.home_page.save_revision().publish()

    def _uploaded_file(self, name: str = "source.png") -> SimpleUploadedFile:
        return SimpleUploadedFile(name, base64.b64decode(PNG_DATA), content_type="image/png")

    def test_form_saves_generated_image_from_data_url(self):
        instance = ImageComposition(page=self.home_page)
        form = ImageCompositionForm(
            data={
                "canvas_width": 200,
                "canvas_height": 120,
                "rect_x": 10,
                "rect_y": 12,
                "rect_width": 40,
                "rect_height": 50,
                "generated_image_data": DATA_URL,
            },
            files={"source_image": self._uploaded_file()},
            instance=instance,
        )

        self.assertTrue(form.is_valid(), form.errors)
        composition = form.save()

        self.assertEqual(composition.canvas_width, 200)
        self.assertEqual(composition.rect_height, 50)
        self.assertTrue(composition.source_image.name)
        self.assertTrue(composition.generated_image.name)
        self.assertTrue(composition.generated_image.storage.exists(composition.generated_image.name))

    def test_form_keeps_existing_generated_image_without_new_data(self):
        composition = ImageComposition(page=self.home_page)
        composition.source_image.save("source.png", ContentFile(base64.b64decode(PNG_DATA)), save=False)
        composition.generated_image.save(
            "generated.png",
            ContentFile(base64.b64decode(PNG_DATA)),
            save=False,
        )
        composition.canvas_width = 100
        composition.canvas_height = 60
        composition.rect_x = 5
        composition.rect_y = 6
        composition.rect_width = 20
        composition.rect_height = 25
        composition.save()

        original_generated_name = composition.generated_image.name

        form = ImageCompositionForm(
            data={
                "canvas_width": composition.canvas_width,
                "canvas_height": composition.canvas_height,
                "rect_x": composition.rect_x,
                "rect_y": composition.rect_y,
                "rect_width": composition.rect_width,
                "rect_height": composition.rect_height,
                "generated_image_data": "",
            },
            files={},
            instance=composition,
        )

        self.assertTrue(form.is_valid(), form.errors)
        updated = form.save()
        self.assertEqual(updated.generated_image.name, original_generated_name)
