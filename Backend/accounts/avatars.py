import base64
import binascii
import io
import uuid

from django.http import HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe
from PIL import Image, ImageOps, UnidentifiedImageError

from .models import ProfilePicture
from .views import credentials, throttled


MAX_UPLOAD = 384 * 1024
MAX_STORED = 96 * 1024
SIZE = 256


def normalize_avatar(encoded):
    """Decode actual image bytes, enforce bounds, and discard source metadata."""
    if not isinstance(encoded, str) or not encoded or len(encoded) > 4 * ((MAX_UPLOAD + 2) // 3):
        raise ValueError("Choose an image under 384 KB after resizing.")
    try:
        raw = base64.b64decode(encoded, validate=True)
        if len(raw) > MAX_UPLOAD:
            raise ValueError("Choose an image under 384 KB after resizing.")
        with Image.open(io.BytesIO(raw), formats=["JPEG", "PNG", "WEBP"]) as source:
            if source.width * source.height > 16_000_000 or max(source.size) > 4096:
                raise ValueError("The image is too large.")
            if getattr(source, "n_frames", 1) != 1:
                raise ValueError("Animated images are not supported.")
            oriented = ImageOps.exif_transpose(source).convert("RGBA")
            square = ImageOps.fit(oriented, (SIZE, SIZE), method=Image.Resampling.LANCZOS)
            # A fresh RGB image cannot carry original EXIF, GPS, or other metadata.
            clean = Image.new("RGB", (SIZE, SIZE), "white")
            clean.paste(square, mask=square.getchannel("A"))
            output = io.BytesIO()
            clean.save(output, format="JPEG", quality=85, optimize=True)
            result = output.getvalue()
            if len(result) > MAX_STORED:
                raise ValueError("The image could not be compressed.")
            return result
    except (binascii.Error, UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError) as exc:
        raise ValueError("Choose a valid JPEG, PNG, or WebP image.") from exc


@never_cache
@require_POST
def update_avatar(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to change your profile picture."}, status=401)
    if throttled("profile-picture", str(request.user.pk)):
        return JsonResponse({"error": "Too many picture changes. Try again in a few minutes."}, status=429)
    data = credentials(request)
    if data.get("remove") is True:
        ProfilePicture.objects.filter(user=request.user).delete()
        return JsonResponse({"avatar_version": None})
    try:
        image = normalize_avatar(data.get("image"))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    picture, _ = ProfilePicture.objects.update_or_create(
        user=request.user, defaults={"image": image, "version": uuid.uuid4()},
    )
    return JsonResponse({"avatar_version": picture.version})


@require_safe
def avatar_image(request, version):
    # Public forum avatars; never return account identity or original upload bytes.
    image = ProfilePicture.objects.filter(version=version, user__is_active=True).values_list("image", flat=True).first()
    if image is None:
        response = HttpResponse(status=404)
        response["Cache-Control"] = "no-store"
        return response
    response = HttpResponse(bytes(image), content_type="image/jpeg")
    response["Cache-Control"] = "public, max-age=60"
    response["X-Content-Type-Options"] = "nosniff"
    return response
