from __future__ import annotations

import json

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from home.models import HomePage

from .models import ImageComposition


@login_required
@require_POST
def save_composition(request: HttpRequest, page_id: int) -> JsonResponse:
    page = get_object_or_404(HomePage, pk=page_id)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    source_data = payload.get("source_image")
    generated_data = payload.get("generated_image")
    if not source_data or not generated_data:
        return JsonResponse({"error": "Missing image data"}, status=400)

    rect_width = int(payload.get("rect_width", 0) or 0)
    rect_height = int(payload.get("rect_height", 0) or 0)
    if rect_width <= 0 or rect_height <= 0:
        return JsonResponse({"error": "Rectangle dimensions must be greater than zero"}, status=400)

    canvas_width = int(payload.get("canvas_width", 0) or 0)
    canvas_height = int(payload.get("canvas_height", 0) or 0)
    if canvas_width <= 0 or canvas_height <= 0:
        return JsonResponse({"error": "Canvas dimensions must be greater than zero"}, status=400)

    rect_x = max(0, int(payload.get("rect_x", 0) or 0))
    rect_y = max(0, int(payload.get("rect_y", 0) or 0))

    try:
        composition = ImageComposition.from_data_urls(
            page,
            source_data_url=source_data,
            generated_data_url=generated_data,
            canvas_width=canvas_width,
            canvas_height=canvas_height,
            rect_x=rect_x,
            rect_y=rect_y,
            rect_width=rect_width,
            rect_height=rect_height,
            original_filename=payload.get("filename"),
        )
    except ValueError as exc:  # pragma: no cover - defensive branch
        return JsonResponse({"error": str(exc)}, status=400)

    data = composition.as_dict()
    return JsonResponse({
        "id": composition.pk,
        "generated_url": data.get("generated_url"),
        "source_url": data.get("source_url"),
        "rect": {
            "width": data.get("rect_width"),
            "height": data.get("rect_height"),
            "x": data.get("rect_x"),
            "y": data.get("rect_y"),
        },
    })
