from wagtail.admin.panels import Panel

from .models import ImageComposition


class ComposerPanel(Panel):
    template_name = "wagtailadmin/image_composer_panel.html"

    def clone(self):  # pragma: no cover - simple passthrough
        return self.__class__()

    class BoundPanel(Panel.BoundPanel):
        template_name = "wagtailadmin/image_composer_panel.html"

        def get_context_data(self, parent_context):
            context = super().get_context_data(parent_context)
            form = parent_context.get("form")
            instance = None
            if form is not None:
                instance = getattr(form, "instance", None)
            if instance is None:
                instance = parent_context.get("instance")

            context["form"] = form
            context["instance"] = instance

            composition_data = None
            if instance is not None and hasattr(instance, "as_dict"):
                composition_data = instance.as_dict()

            context["composition_data"] = composition_data
            return context


# Backwards compatibility for earlier imports
ImageComposerPanel = ComposerPanel


ImageComposition.panels = [ComposerPanel()]
