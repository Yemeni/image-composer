from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _

from modelcluster.fields import ParentalKey

from wagtail.admin.panels import FieldPanel
from wagtail.admin.panels import FieldRowPanel
from wagtail.models import Orderable


class ImageComposition(Orderable):
    """Stores rectangle metadata and image references for a composed asset."""

    page = ParentalKey(
        "wagtailcore.Page",
        on_delete=models.CASCADE,
        related_name="image_compositions",
    )
    source_image = models.ForeignKey(
        "wagtailimages.Image",
        on_delete=models.CASCADE,
        related_name="composer_source_images",
        verbose_name=_("Source image"),
    )
    generated_image = models.ForeignKey(
        "wagtailimages.Image",
        on_delete=models.SET_NULL,
        related_name="composer_generated_images",
        blank=True,
        null=True,
        verbose_name=_("Generated image"),
    )
    canvas_width = models.PositiveIntegerField(verbose_name=_("Canvas width"))
    canvas_height = models.PositiveIntegerField(verbose_name=_("Canvas height"))
    width = models.PositiveIntegerField(verbose_name=_("Rectangle width"))
    height = models.PositiveIntegerField(verbose_name=_("Rectangle height"))
    position_x = models.IntegerField(verbose_name=_("Left offset"))
    position_y = models.IntegerField(verbose_name=_("Top offset"))
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        FieldRowPanel(
            [
                FieldPanel("source_image"),
                FieldPanel("generated_image"),
            ]
        ),
        FieldPanel("canvas_width"),
        FieldPanel("canvas_height"),
        FieldPanel("width"),
        FieldPanel("height"),
        FieldPanel("position_x"),
        FieldPanel("position_y"),
    ]

    class Meta(Orderable.Meta):
        verbose_name = _("Image composition")
        verbose_name_plural = _("Image compositions")

    def __str__(self) -> str:  # pragma: no cover - human readable output
        return f"Composition for {self.source_image} ({self.width}×{self.height} at {self.position_x},{self.position_y})"

    @property
    def rect_percentages(self) -> dict[str, float]:
        """Return rectangle metrics expressed as percentages of the canvas size."""

        if not self.canvas_width or not self.canvas_height:
            return {"left": 0.0, "top": 0.0, "width": 0.0, "height": 0.0}

        return {
            "left": (self.position_x / self.canvas_width) * 100,
            "top": (self.position_y / self.canvas_height) * 100,
            "width": (self.width / self.canvas_width) * 100,
            "height": (self.height / self.canvas_height) * 100,
        }
