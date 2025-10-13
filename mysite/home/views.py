import json

from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from wagtail.models import Page, Site

from .models import HomePage, RectangleComposition


def home(request):
    site = Site.find_for_request(request)
    if site is None:
        raise Http404("No site configured")
    return site.root_page.specific.serve(request)


@login_required
@require_POST
def rectangle_composer_save(request, page_id):
    page = get_object_or_404(Page, pk=page_id).specific
    if not isinstance(page, HomePage):
        raise Http404("Unsupported page type for rectangle composer")

    if not page.permissions_for_user(request.user).can_edit():
        return JsonResponse({"error": "Forbidden"}, status=403)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError as exc:  # pragma: no cover - defensive branch
        return JsonResponse({"error": "Invalid JSON", "details": str(exc)}, status=400)

    def _clean_int(value, field_name, min_value=None):
        try:
            converted = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field_name} must be an integer")
        if min_value is not None and converted < min_value:
            raise ValueError(f"{field_name} must be at least {min_value}")
        return converted

    try:
        width = _clean_int(payload.get("width"), "width", 1)
        height = _clean_int(payload.get("height"), "height", 1)
        pos_x = _clean_int(payload.get("pos_x"), "pos_x")
        pos_y = _clean_int(payload.get("pos_y"), "pos_y")
        canvas_width = _clean_int(payload.get("canvas_width"), "canvas_width", 1)
        canvas_height = _clean_int(payload.get("canvas_height"), "canvas_height", 1)
        color = payload.get("color", "#000000")
        if not isinstance(color, str):
            raise ValueError("color must be a string")
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    rectangle = RectangleComposition.objects.create(
        page=page,
        canvas_width=canvas_width,
        canvas_height=canvas_height,
        width=width,
        height=height,
        position_x=pos_x,
        position_y=pos_y,
        fill_color=color,
    )

    return JsonResponse(
        {
            "id": rectangle.pk,
            "width": rectangle.width,
            "height": rectangle.height,
            "position_x": rectangle.position_x,
            "position_y": rectangle.position_y,
            "fill_color": rectangle.fill_color,
        }
    )
