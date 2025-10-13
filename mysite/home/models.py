from django.db import models

from modelcluster.fields import ParentalKey

from wagtail.admin.panels import FieldPanel, InlinePanel
from wagtail.models import Orderable, Page

from .panels import RectangleComposerPanel


class RectangleComposition(Orderable):
    page = ParentalKey("home.HomePage", related_name="rectangle_compositions", on_delete=models.CASCADE)
    canvas_width = models.PositiveIntegerField(default=600)
    canvas_height = models.PositiveIntegerField(default=400)
    width = models.PositiveIntegerField(help_text="Rectangle width in pixels")
    height = models.PositiveIntegerField(help_text="Rectangle height in pixels")
    position_x = models.IntegerField(help_text="Horizontal offset from the canvas origin")
    position_y = models.IntegerField(help_text="Vertical offset from the canvas origin")
    fill_color = models.CharField(max_length=32, default="#ff0000", help_text="CSS color value used to draw the rectangle")

    panels = [
        FieldPanel("canvas_width"),
        FieldPanel("canvas_height"),
        FieldPanel("width"),
        FieldPanel("height"),
        FieldPanel("position_x"),
        FieldPanel("position_y"),
        FieldPanel("fill_color"),
    ]

    def __str__(self):  # pragma: no cover - human readable representation
        return f"Rectangle {self.width}x{self.height} at ({self.position_x}, {self.position_y})"


class HomePage(Page):
    content_panels = Page.content_panels + [
        InlinePanel("rectangle_compositions", label="Saved rectangles"),
        RectangleComposerPanel(),
    ]
