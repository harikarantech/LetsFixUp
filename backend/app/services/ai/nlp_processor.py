import re
from typing import Any, Dict, List
from app.core.config import settings
from app.utils.validators import sanitize_untrusted_text


class MultilingualNLPProcessor:
    """
    Section 7.3 Multilingual NLP:
    Supports English, Tamil (Unicode U+0B80..U+0BFF), Hindi (Devanagari U+0900..U+097F),
    and code-mixed descriptions while preserving original citizen text.
    """

    MODEL_VERSION = settings.AI_NLP_MODEL_VERSION

    CATEGORY_KEYWORDS: Dict[str, List[str]] = {
        "road_infrastructure": [
            "pothole", "road", "footpath", "pavement", "asphalt", "crater", "bridge", "speedbreaker",
            "சாலை", "குழி", "நடைபாதை", "सड़क", "गड्ढा", "फुटपाथ",
        ],
        "waste_sanitation": [
            "garbage", "trash", "bin", "waste", "dump", "sewage", "filth", "litter", "smell",
            "குப்பை", "கழிவு", "சாக்கடை", "कचरा", "कूड़ा", "गंदगी", "नाली",
        ],
        "water": [
            "water", "leak", "leakage", "pipe", "stagnant", "drain", "drainage", "flood", "waterlogging",
            "தண்ணீர்", "நீர்", "வடிகால்", "கசிவு", "पानी", "जलभराव", "रिसाव", "पाइप",
        ],
        "public_utilities": [
            "streetlight", "light", "lamp", "pole", "wire", "transformer", "bench", "signal", "dark",
            "தெருவிளக்கு", "விளக்கு", "மின்கம்பம்", "स्ट्रीटलाइट", "बिजली", "खंभा", "अंधेरा",
        ],
        "environment": [
            "smoke", "burning", "pollution", "dust", "tree", "air", "fumes", "toxic", "noise",
            "புகை", "மாசு", "மரம்", "धुआं", "प्रदूषण", "पेड़", "आग",
        ],
    }

    URGENCY_TERMS = [
        "accident", "school", "hospital", "children", "live wire", "electrocution",
        "flooding", "blocked", "severe", "danger", "emergency", "fire",
        "ஆபத்து", "பள்ளி", "மருத்துவமனை", "खतरा", "स्कूल", "अस्पताल", "आग",
    ]

    def detect_language(self, text: str) -> str:
        tamil_chars = len(re.findall(r"[\u0B80-\u0BFF]", text))
        hindi_chars = len(re.findall(r"[\u0900-\u097F]", text))
        latin_chars = len(re.findall(r"[A-Za-z]", text))

        present = []
        if latin_chars > 2:
            present.append("en")
        if tamil_chars > 1:
            present.append("ta")
        if hindi_chars > 1:
            present.append("hi")

        if len(present) > 1:
            return f"code-mixed({'+'.join(present)})"
        if present:
            return present[0]
        return "unknown"

    def analyze(self, title: str, description: str, citizen_category: str) -> Dict[str, Any]:
        raw_combined = f"{title}. {description}"
        sanitized = sanitize_untrusted_text(raw_combined)
        lowered = sanitized.lower()
        detected_language = self.detect_language(sanitized)

        matched_keywords: Dict[str, List[str]] = {}
        scores: Dict[str, float] = {cat: 0.1 for cat in self.CATEGORY_KEYWORDS}
        scores["other"] = 0.08

        for cat, keywords in self.CATEGORY_KEYWORDS.items():
            hits = [kw for kw in keywords if kw in lowered]
            matched_keywords[cat] = hits
            scores[cat] += len(hits) * 0.25

        if citizen_category in scores:
            scores[citizen_category] += 0.2

        total = sum(scores.values())
        probs = {k: v / total for k, v in scores.items()}
        suggested_category = max(probs, key=probs.get)
        confidence = round(min(0.96, max(0.42, probs[suggested_category] * 1.4)), 4)

        urgency_hits = [term for term in self.URGENCY_TERMS if term in lowered]

        return {
            "detected_language": detected_language,
            "original_preserved": True,
            "suggested_category": suggested_category,
            "confidence": confidence,
            "matched_keywords": matched_keywords.get(suggested_category, []),
            "urgency_signals": urgency_hits,
            "needs_human_review": confidence < settings.AI_CONFIDENCE_REVIEW_THRESHOLD,
            "model_version": self.MODEL_VERSION,
        }
