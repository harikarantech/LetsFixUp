import io
from typing import Any, Dict, Optional
import numpy as np
from PIL import Image
from app.core.config import settings


class ImageClassifierService:
    """
    Section 7.1 Image Classification Baseline:
    Performs image quality checks (brightness, sharpness/contrast variance) and
    baseline visual feature scoring with calibrated confidence and human-review fallback.
    Designed with a clean interface so a fine-tuned MobileNetV3 / ConvNeXt / ONNX
    vision model can be swapped in without changing callers.
    """

    MODEL_VERSION = settings.AI_IMAGE_MODEL_VERSION

    def classify(
        self,
        image_bytes: Optional[bytes],
        citizen_category: str,
        description_hint: str = "",
    ) -> Dict[str, Any]:
        if not image_bytes:
            return {
                "predicted_category": citizen_category,
                "confidence": 0.40,
                "needs_human_review": True,
                "review_reason": "No image bytes available for visual verification; relying on citizen category.",
                "quality_metrics": {"has_image": False},
                "model_version": self.MODEL_VERSION,
            }

        with Image.open(io.BytesIO(image_bytes)) as img:
            rgb = img.convert("RGB").resize((128, 128))
            arr = np.asarray(rgb, dtype=np.float32) / 255.0

        brightness = float(arr.mean())
        contrast = float(arr.std())
        r_mean, g_mean, b_mean = [float(arr[:, :, c].mean()) for c in range(3)]

        # Quality assessment (Section 7.1 preprocessing & quality checks)
        is_too_dark = brightness < 0.12
        is_overexposed = brightness > 0.94
        is_blurry_or_flat = contrast < 0.06

        if is_too_dark or is_overexposed or is_blurry_or_flat:
            reason = (
                "Image too dark"
                if is_too_dark
                else "Image overexposed"
                if is_overexposed
                else "Low visual contrast / potential blur"
            )
            return {
                "predicted_category": citizen_category,
                "confidence": 0.38,
                "needs_human_review": True,
                "review_reason": f"Poor image quality detected ({reason}); flagged for human review.",
                "quality_metrics": {
                    "brightness": round(brightness, 4),
                    "contrast": round(contrast, 4),
                },
                "model_version": self.MODEL_VERSION,
            }

        # Baseline spectral + contextual prior scoring
        scores = {
            "road_infrastructure": 0.25 + (0.25 if abs(r_mean - g_mean) < 0.05 and brightness < 0.55 else 0.0),
            "waste_sanitation": 0.22 + (0.24 if r_mean > b_mean and contrast > 0.18 else 0.0),
            "water": 0.20 + (0.28 if b_mean >= r_mean and brightness < 0.65 else 0.0),
            "public_utilities": 0.20 + (0.24 if brightness < 0.35 and contrast > 0.20 else 0.0),
            "environment": 0.20 + (0.26 if g_mean > r_mean or (brightness > 0.65 and contrast < 0.16) else 0.0),
            "other": 0.15,
        }
        if citizen_category in scores:
            scores[citizen_category] += 0.28

        total = sum(scores.values())
        probs = {k: v / total for k, v in scores.items()}
        predicted_category = max(probs, key=probs.get)
        confidence = round(min(0.95, max(0.35, probs[predicted_category] * 1.45)), 4)
        needs_review = confidence < settings.AI_CONFIDENCE_REVIEW_THRESHOLD or predicted_category == "other"

        return {
            "predicted_category": predicted_category,
            "confidence": confidence,
            "category_probabilities": {k: round(v, 4) for k, v in probs.items()},
            "needs_human_review": needs_review,
            "review_reason": (
                "Confidence below auto-triage threshold; human reviewer confirmation required."
                if needs_review
                else "Visual features align with predicted civic category."
            ),
            "quality_metrics": {
                "brightness": round(brightness, 4),
                "contrast": round(contrast, 4),
            },
            "model_version": self.MODEL_VERSION,
        }
