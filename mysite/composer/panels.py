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
            instance = parent_context.get("instance")
            context["instance"] = instance
            composition = None
            if instance is not None and instance.pk:
                composition = (
                    ImageComposition.objects.filter(page=instance)
                    .order_by("-updated_at")
                    .first()
                )
            context["composition"] = composition
            context["composition_data"] = composition.as_dict() if composition else None
            return context


# Backwards compatibility for earlier imports
ImageComposerPanel = ComposerPanel
