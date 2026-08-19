"""
AI logic for FitAI Coach — now using Google Gemini instead of OpenAI.
Two-call pattern: cheap/fast model for intent detection, then a data-grounded
reply generation call — keeps API cost low and answers accurate.
"""
import os
import json
from google import genai
from google.genai import types

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

INTENT_MODEL = "gemini-3.5-flash-lite"
REPLY_MODEL = "gemini-3.5-flash-lite"        # swap to gemini-2.5-pro if you want higher quality replies


def detect_intent(message: str) -> dict:
    """Classify what the user wants. Returns e.g. {"intent": "diet_request", "meal": "breakfast"}"""
    response = client.models.generate_content(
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
    return json.loads(response.text)


def generate_reply(user_message: str, context: dict, language: str = "en") -> str:
    """
    context: dict with relevant DB rows already fetched (user profile + matched
    diet/exercise/yoga content) so the model personalizes instead of inventing facts.
    """
    response = client.models.generate_content(
        model=REPLY_MODEL,
        contents=user_message,
        config=types.GenerateContentConfig(
            system_instruction=(
                f"You are FitAI Coach, a warm and encouraging WhatsApp health assistant. "
                f"Reply in {language} (Gujarati/Hindi/English as requested). "
                f"Keep replies short and WhatsApp-friendly (under 300 characters), light on emoji. "
                f"Use ONLY the facts given in context — do not invent nutrition or exercise data. "
                f"Context: {json.dumps(context)}"
            ),
        ),
    )
    return response.text