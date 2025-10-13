import base64
import json
from typing import Optional

from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.crypto import get_random_string
from django.utils.text import slugify
from django.views.decorators.http import require_GET, require_POST

from wagtail.images import get_image_model
from wagtail.models import Page

from .models import ImageComposition


def _decode_data_url(data_url: str, *, title: Optional[str] = None):
    if ";base64," not in data_url:
        raise ValueError("generated_image must be a base64 data URL")

    header, encoded = data_url.split(";base64,", 1)
    if not header.startswith("data:image/"):
        raise ValueError("generated_image must be an image data URL")

    try:
        binary_data = base64.b64decode(encoded)
    except (TypeError, ValueError) as exc:  # pragma: no cover - defensive branch
        raise ValueError("generated_image payload could not be decoded") from exc

    extension = header.split("/", 1)[1]
    extension = extension.split(";")[0] if ";" in extension else extension
    if not extension:
        extension = "png"

    safe_title = slugify(title or "composition")
    file_name = f"{safe_title or 'composition'}-{get_random_string(8)}.{extension}"

    return ContentFile(binary_data, name=file_name)


@login_required
@require_POST
def upload_source_image(request):
    if not request.user.has_perm("wagtailadmin.access_admin"):
        return JsonResponse({"error": "Forbidden"}, status=403)

    image_file = request.FILES.get("image")
    if not image_file:
        return JsonResponse({"error": "No image supplied"}, status=400)

    title = request.POST.get("title") or image_file.name

    ImageModel = get_image_model()
    image = ImageModel(title=title, file=image_file)

    try:
        image.full_clean()
    except ValidationError as exc:
        return JsonResponse({"error": exc.message_dict}, status=400)

    image.save()

    return JsonResponse(
        {
            "id": image.pk,
            "title": image.title,
            "file_url": image.file.url,
            "width": image.width,
            "height": image.height,
        }
    )


@login_required
@require_POST
def save_composition(request, page_id):
    page = get_object_or_404(Page, pk=page_id).specific

    if not page.permissions_for_user(request.user).can_edit():
        return JsonResponse({"error": "Forbidden"}, status=403)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    def _clean_int(value, field_name, *, minimum=None):
        try:
            number = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field_name} must be an integer")
        if minimum is not None and number < minimum:
            raise ValueError(f"{field_name} must be at least {minimum}")
        return number

    try:
        source_image_id = _clean_int(payload.get("source_image"), "source_image", minimum=1)
        width = _clean_int(payload.get("width"), "width", minimum=1)
        height = _clean_int(payload.get("height"), "height", minimum=1)
        pos_x = _clean_int(payload.get("pos_x"), "pos_x")
        pos_y = _clean_int(payload.get("pos_y"), "pos_y")
        canvas_width = _clean_int(payload.get("canvas_width"), "canvas_width", minimum=1)
        canvas_height = _clean_int(payload.get("canvas_height"), "canvas_height", minimum=1)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    ImageModel = get_image_model()
    try:
        source_image = ImageModel.objects.get(pk=source_image_id)
    except ImageModel.DoesNotExist:
        return JsonResponse({"error": "Source image not found"}, status=404)

    generated_data = payload.get("generated_image")
    generated_image = None
    if generated_data:
        try:
            image_file = _decode_data_url(
                generated_data,
                title=payload.get("title") or f"{source_image.title} composition",
            )
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        ImageModel = get_image_model()
        generated_image = ImageModel(title=f"Generated from {source_image.title}", file=image_file)
        try:
            generated_image.full_clean()
        except ValidationError as exc:
            return JsonResponse({"error": exc.message_dict}, status=400)
        generated_image.save()

    composition = ImageComposition.objects.create(
        page=page,
        source_image=source_image,
        generated_image=generated_image,
        canvas_width=canvas_width,
        canvas_height=canvas_height,
        width=width,
        height=height,
        position_x=pos_x,
        position_y=pos_y,
    )

    return JsonResponse(
        {
            "id": composition.pk,
            "source_image": composition.source_image_id,
            "generated_image": composition.generated_image_id,
            "width": composition.width,
            "height": composition.height,
            "pos_x": composition.position_x,
            "pos_y": composition.position_y,
            "canvas_width": composition.canvas_width,
            "canvas_height": composition.canvas_height,
            "created_at": composition.created_at.isoformat(),
        },
        status=201,
    )


@login_required
@require_GET
def image_details(request, image_id):
    if not request.user.has_perm("wagtailadmin.access_admin"):
        return JsonResponse({"error": "Forbidden"}, status=403)

    ImageModel = get_image_model()
    try:
        image = ImageModel.objects.get(pk=image_id)
    except ImageModel.DoesNotExist:
        return JsonResponse({"error": "Not found"}, status=404)

    return JsonResponse(
        {
            "id": image.pk,
            "title": image.title,
            "file_url": image.file.url,
            "width": image.width,
            "height": image.height,
        }
    )
