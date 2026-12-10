import hashlib
import io
import re
from typing import Tuple
from PIL import Image, UnidentifiedImageError
from app.core.config import settings

ALLOWED_IMAGE_FORMATS = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}

INJECTION_PATTERNS = [
    r"ignore\s+previous\s+instructions",
    r"system\s*prompt",
    r"<\|im_start\|>",
    r"you\s+are\s+now\s+in\s+developer\s+mode",
]


def sanitize_untrusted_text(text: str) -> str:
    """
    Section 10 Security Guardrail:
    Treat citizen-submitted descriptions as untrusted data and strip prompt-injection
    control markers before downstream NLP or AI processing.
    """
    cleaned = text.strip()
    for pattern in INJECTION_PATTERNS:
        cleaned = re.sub(pattern, "[filtered]", cleaned, flags=re.IGNORECASE)
    return cleaned


def validate_and_strip_exif_image(raw_bytes: bytes) -> Tuple[bytes, str, str, dict]:
    """
    Section 10 Media Security:
    1. Enforce maximum file size.
    2. Decode safely via Pillow (verifies magic bytes and structure, not just Content-Type).
    3. Re-encode pixel data without EXIF/GPS/camera serial metadata.
    4. Return cleaned bytes, canonical MIME type, SHA-256 checksum, and safe metadata.
    """
    if not raw_bytes:
        raise ValueError("Uploaded file is empty.")
    if len(raw_bytes) > settings.MAX_UPLOAD_BYTES:
        raise ValueError(f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_BYTES} bytes.")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()
        with Image.open(io.BytesIO(raw_bytes)) as img:
            fmt = (img.format or "").upper()
            if fmt not in ALLOWED_IMAGE_FORMATS:
                raise ValueError(f"Unsupported image format: {fmt}. Allowed: JPEG, PNG, WEBP.")
            mime_type = ALLOWED_IMAGE_FORMATS[fmt]
            width, height = img.size
            if width < 32 or height < 32:
                raise ValueError("Image dimensions are too small (minimum 32x32 pixels).")

            # Re-save without EXIF metadata
            clean_img = Image.new(img.mode if img.mode in ("RGB", "RGBA", "L") else "RGB", img.size)
            clean_img.putdata(list(img.convert(clean_img.mode).getdata()))
            out_buf = io.BytesIO()
            clean_img.save(out_buf, format=fmt, quality=88)
            clean_bytes = out_buf.getvalue()
    except UnidentifiedImageError as exc:
        raise ValueError("Invalid image file: unable to decode image bytes.") from exc

    checksum = hashlib.sha256(clean_bytes).hexdigest()
    safe_metadata = {
        "width": width,
        "height": height,
        "format": fmt,
        "exif_stripped": True,
        "size_bytes": len(clean_bytes),
    }
    return clean_bytes, mime_type, checksum, safe_metadata
