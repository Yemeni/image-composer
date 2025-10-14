from wagtail.models import Page

from composer.panels import ComposerPanel


class HomePage(Page):
    content_panels = Page.content_panels + [
        ComposerPanel(),
    ]
