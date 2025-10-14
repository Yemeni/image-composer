from __future__ import annotations

import base64
import mimetypes
import pathlib
from django.core.files.base import ContentFile
from django.db import models


class ImageComposition(models.Model):
    page = models.ForeignKey(
        "home.HomePage",
        on_delete=models.CASCADE,
        related_name="image_compositions",
    )
    source_image = models.ImageField(upload_to="composer/source/")
    generated_image = models.ImageField(upload_to="composer/generated/")
    canvas_width = models.PositiveIntegerField()
    canvas_height = models.PositiveIntegerField()
    rect_x = models.PositiveIntegerField()
    rect_y = models.PositiveIntegerField()
    rect_width = models.PositiveIntegerField()
    rect_height = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self) -> str:  # pragma: no cover - trivial representation
        return f"Composition for {self.page}"

    @staticmethod
    def _extension_for_mime(mime: str | None, default: str = ".png") -> str:
        if not mime:
            return default
        ext = mimetypes.guess_extension(mime)
        if ext:
            return ext
        if "/" in mime:
            subtype = mime.split("/", 1)[1]
            if subtype:
                return "." + subtype
        return default

    @classmethod
    def from_data_urls(
        cls,
        page,
        *,
        source_data_url: str,
        generated_data_url: str,
        canvas_width: int,
        canvas_height: int,
        rect_x: int,
        rect_y: int,
        rect_width: int,
        rect_height: int,
        original_filename: str | None = None,
    ) -> "ImageComposition":
        composition, _ = cls.objects.get_or_create(page=page)
        composition.canvas_width = canvas_width
        composition.canvas_height = canvas_height
        composition.rect_x = rect_x
        composition.rect_y = rect_y
        composition.rect_width = rect_width
        composition.rect_height = rect_height

        source_file = cls.decode_data_url(source_data_url, original_filename)
        generated_file = cls.decode_data_url(generated_data_url, original_filename, suffix="-generated")

        if composition.source_image:
            composition.source_image.delete(save=False)
        if composition.generated_image:
            composition.generated_image.delete(save=False)

        composition.source_image.save(source_file.name, source_file, save=False)
        composition.generated_image.save(generated_file.name, generated_file, save=False)
        composition.save()
        return composition

    @staticmethod
    def decode_data_url(data_url: str, original_filename: str | None, suffix: str = "") -> ContentFile:
        if ";base64," not in data_url:
            raise ValueError("Invalid data URL")
        header, b64data = data_url.split(";base64,", 1)
        mime = header.split(":", 1)[1] if ":" in header else None
        binary = base64.b64decode(b64data)

        base_name = pathlib.Path(original_filename or "upload").stem or "upload"
        ext = ImageComposition._extension_for_mime(mime)
        name = f"{base_name}{suffix or ''}{ext}"
        return ContentFile(binary, name=name)

    def as_dict(self) -> dict[str, object]:
        return {
            "canvas_width": self.canvas_width,
            "canvas_height": self.canvas_height,
            "rect_x": self.rect_x,
            "rect_y": self.rect_y,
            "rect_width": self.rect_width,
            "rect_height": self.rect_height,
            "source_url": self.source_image.url if self.source_image else None,
            "generated_url": self.generated_image.url if self.generated_image else None,
            "filename": pathlib.Path(self.source_image.name).name if self.source_image else None,
            "updated_at": self.updated_at.isoformat(),
        }


__all__ = ["ImageComposition"]
