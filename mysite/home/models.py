from wagtail.admin.panels import InlinePanel
from wagtail.models import Page

from composer.panels import ImageComposerPanel


class HomePage(Page):
    content_panels = Page.content_panels + [
        InlinePanel("image_compositions", label="Image compositions"),
        ImageComposerPanel(),
    ]
