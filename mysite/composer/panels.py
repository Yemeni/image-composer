from wagtail.admin.panels import Panel


class ComposerPanel(Panel):
    template_name = "wagtailadmin/image_composer_panel.html"

    def clone(self):  # pragma: no cover - simple passthrough
        return self.__class__()

    class BoundPanel(Panel.BoundPanel):
        template_name = "wagtailadmin/image_composer_panel.html"

        def get_context_data(self, parent_context):
            context = super().get_context_data(parent_context)
            context["instance"] = parent_context.get("instance")
            return context


# Backwards compatibility for earlier imports
ImageComposerPanel = ComposerPanel
