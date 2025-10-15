from __future__ import annotations

import base64
import mimetypes
import pathlib
from typing import Any

from django import forms
from django.core.files.base import ContentFile
from django.db import models

from modelcluster.fields import ParentalKey
from wagtail.models import Orderable


class ImageComposition(Orderable):
    page = ParentalKey(
        "home.HomePage",
        on_delete=models.CASCADE,
        related_name="image_compositions",
    )
    source_image = models.ImageField(upload_to="composer/source/", blank=True, null=True)
    canvas_width = models.PositiveIntegerField(default=0)
    canvas_height = models.PositiveIntegerField(default=0)
    rect_x = models.PositiveIntegerField(default=0)
    rect_y = models.PositiveIntegerField(default=0)
    rect_width = models.PositiveIntegerField(default=0)
    rect_height = models.PositiveIntegerField(default=0)
    generated_image = models.ImageField(upload_to="composer/generated/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order"]

    def __str__(self) -> str:  # pragma: no cover - trivial representation
        return f"Composition #{self.pk or 'unsaved'}"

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

    @staticmethod
    def decode_data_url(
        data_url: str,
        original_filename: str | None,
        *,
        suffix: str = "",
    ) -> ContentFile:
        if ";base64," not in data_url:
            raise ValueError("Invalid data URL")
        header, b64data = data_url.split(";base64,", 1)
        mime = header.split(":", 1)[1] if ":" in header else None
        binary = base64.b64decode(b64data)

        base_name = pathlib.Path(original_filename or "upload").stem or "upload"
        ext = ImageComposition._extension_for_mime(mime)
        name = f"{base_name}{suffix}{ext}"
        return ContentFile(binary, name=name)

    def as_dict(self) -> dict[str, Any]:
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
        }


class ImageCompositionForm(forms.ModelForm):
    generated_image_data = forms.CharField(widget=forms.HiddenInput(), required=False)

    class Meta:
        model = ImageComposition
        fields = [
            "source_image",
            "canvas_width",
            "canvas_height",
            "rect_x",
            "rect_y",
            "rect_width",
            "rect_height",
        ]
        widgets = {
            "source_image": forms.FileInput(attrs={"class": "asset-composer__file", "accept": "image/*"}),
            "canvas_width": forms.HiddenInput(attrs={"data-asset-composer-field": "canvasWidth"}),
            "canvas_height": forms.HiddenInput(attrs={"data-asset-composer-field": "canvasHeight"}),
            "rect_x": forms.HiddenInput(attrs={"data-asset-composer-field": "rectX"}),
            "rect_y": forms.HiddenInput(attrs={"data-asset-composer-field": "rectY"}),
            "rect_width": forms.HiddenInput(attrs={"data-asset-composer-field": "rectWidth"}),
            "rect_height": forms.HiddenInput(attrs={"data-asset-composer-field": "rectHeight"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["source_image"].required = False
        widget = self.fields["source_image"].widget
        widget.attrs.setdefault("class", "asset-composer__file")
        widget.attrs.setdefault("accept", "image/*")
        widget.attrs.setdefault("data-asset-composer-input", "file")
        self.fields["canvas_width"].required = False
        self.fields["canvas_height"].required = False
        self.fields["rect_x"].required = False
        self.fields["rect_y"].required = False
        self.fields["rect_width"].required = False
        self.fields["rect_height"].required = False
        self.fields["generated_image_data"].widget.attrs.update(
            {"data-asset-composer-field": "generatedImage"}
        )

    def save(self, commit: bool = True):
        instance: ImageComposition = super().save(commit=False)

        data_url = self.cleaned_data.get("generated_image_data")
        if data_url:
            original = None
            upload = self.cleaned_data.get("source_image")
            if upload and hasattr(upload, "name"):
                original = upload.name
            elif instance.source_image:
                original = pathlib.Path(instance.source_image.name).name

            content = ImageComposition.decode_data_url(
                data_url,
                original_filename=original,
                suffix="-generated",
            )

            if instance.generated_image:
                instance.generated_image.delete(save=False)

            instance.generated_image.save(content.name, content, save=False)

        if commit:
            instance.save()
            self.save_m2m()
        return instance


ImageComposition.base_form_class = ImageCompositionForm


__all__ = ["ImageComposition", "ImageCompositionForm"]
