"""
AI logic for FitAI Coach — now using Google Gemini instead of OpenAI.
Two-call pattern: cheap/fast model for intent detection, then a data-grounded
reply generation call — keeps API cost low and answers accurate.

The Gemini client is created lazily (on first use), so the rest of the app
(API, admin, Swagger) still starts when GEMINI_API_KEY is not set.
"""
import os
import json
import logging

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

INTENT_MODEL = "gemini-3.5-flash-lite"
REPLY_MODEL = "gemini-3.5-flash-lite"        # swap to gemini-2.5-pro if you want higher quality replies

VALID_INTENTS = {
    "chat", "diet_request", "exercise_request", "yoga_request",
    "log_water", "log_steps", "progress_report",
}

_client = None


class AIServiceError(Exception):
    """Raised when Gemini is not configured or the API call fails."""


def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise AIServiceError("GEMINI_API_KEY is not set")
        _client = genai.Client(api_key=api_key)
    return _client


def detect_intent(message: str) -> dict:
    """
    Classify what the user wants. Returns e.g. {"intent": "diet_request", "meal": "breakfast"}.
    Never raises: falls back to {"intent": "chat"} if Gemini fails or returns bad JSON.
    """
    try:
        response = _get_client().models.generate_content(
            model=INTENT_MODEL,
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Classify the WhatsApp health-coach message into JSON only, no prose. "
                    "Schema: {\"intent\": one of "
                    "[chat, diet_request, exercise_request, yoga_request, log_water, log_steps, progress_report], "
                    "\"meal\": optional string, \"amount_ml\": optional int, \"steps\": optional int}"
                ),
                response_mime_type="application/json",
            ),
        )
        data = json.loads(response.text)
        if not isinstance(data, dict) or data.get("intent") not in VALID_INTENTS:
            return {"intent": "chat"}
        return data
    except Exception as exc:  # network, auth, quota, bad JSON...
        logger.warning("Intent detection failed: %s", exc)
        return {"intent": "chat"}


def generate_reply(user_message: str, context: dict, language: str = "en") -> str:
    """
    context: dict with relevant DB rows already fetched (user profile + matched
    diet/exercise/yoga content) so the model personalizes instead of inventing facts.

    Raises AIServiceError if Gemini is not configured or the call fails,
    so the caller can send a friendly fallback message.
    """
    try:
        response = _get_client().models.generate_content(
            model=REPLY_MODEL,
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=(
                    f"You are FitAI Coach, a warm and encouraging WhatsApp health assistant. "
                    f"Reply in {language} (Gujarati/Hindi/English as requested). "
                    f"Keep replies short and WhatsApp-friendly (under 300 characters), light on emoji. "
                    f"Use ONLY the facts given in context — do not invent nutrition or exercise data. "
                    f"Context: {json.dumps(context, default=str)}"
                ),
            ),
        )
    except AIServiceError:
        raise
    except Exception as exc:
        raise AIServiceError(str(exc)) from exc

    text = (response.text or "").strip()
    if not text:
        raise AIServiceError("Gemini returned an empty reply")
    return text
