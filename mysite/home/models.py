from wagtail.admin.panels import InlinePanel
from wagtail.models import Page


class HomePage(Page):
    content_panels = Page.content_panels + [
        InlinePanel(
            "image_compositions",
            label="Image compositions",
            min_num=0,
            max_num=5,
        ),
    ]
