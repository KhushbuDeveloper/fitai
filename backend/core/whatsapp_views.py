import os
import json
import logging
import requests
from datetime import time as time_cls, timedelta

from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db.models import Sum
from django.utils import timezone

from .models import User, ChatHistory, Exercise, Yoga, DietPlan, WaterLog, StepsLog
from .ai_service import detect_intent, generate_reply, AIServiceError

logger = logging.getLogger(__name__)

WHATSAPP_VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "fitai_verify_123")
# Older .env files used WHATSAPP_TOKEN / WHATSAPP_PHONE_ID — accept both names.
WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN") or os.getenv("WHATSAPP_TOKEN")
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID") or os.getenv("WHATSAPP_PHONE_ID")


def _positive_int(value, maximum):
    """Return value as an int if it is between 1 and maximum, else None."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    return number if 0 < number <= maximum else None


def send_whatsapp_message(to: str, text: str):
    """Send a plain text WhatsApp message via the Meta WhatsApp Cloud API."""
    if not WHATSAPP_ACCESS_TOKEN or not WHATSAPP_PHONE_NUMBER_ID:
        print(f"[DEV MODE — no WhatsApp creds set] would send to {to}: {text}")
        return

    url = f"https://graph.facebook.com/v20.0/{WHATSAPP_PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {
            "preview_url": False,
            "body": text,
        },
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"[WHATSAPP SEND ERROR] {exc}")


def build_context(intent_data: dict, user: User) -> dict:
    """Fetch database content relevant to the user's detected intent."""
    intent = intent_data.get("intent")

    context = {
        "user_goal": user.goal,
        "user_name": user.name,
        "activity_level": user.activity_level,
        "health_conditions": user.health_conditions or [],
    }

    if intent == "diet_request":
        plans = DietPlan.objects.filter(
            category=user.goal or "weight_loss"
        )

        if user.diet_preference:
            plans = plans.filter(
                diet_type=user.diet_preference
            )

        plans = plans[:3]

        context["diet_options"] = [
            {
                "name": plan.name,
                "calories": plan.calories,
                "meal_type": plan.meal_type,
                "diet_type": plan.diet_type,
            }
            for plan in plans
        ]

    elif intent == "exercise_request":
        exercises = Exercise.objects.filter(
            category=user.goal or "weight_loss"
        )[:3]

        context["exercise_options"] = [
            {
                "name": exercise.name,
                "calories_burn": exercise.calories_burn,
                "steps": exercise.steps,
            }
            for exercise in exercises
        ]

    elif intent == "log_water":
        amount = _positive_int(intent_data.get("amount_ml"), 5000)
        if amount:
            WaterLog.objects.create(user=user, amount_ml=amount)
            context["logged_water_ml"] = amount
        else:
            context["logging_error"] = "Could not read a water amount. Ask the user for it in ml, e.g. 500 ml."
        context["water_today_ml"] = _water_today(user)

    elif intent == "log_steps":
        steps = _positive_int(intent_data.get("steps"), 100000)
        if steps:
            StepsLog.objects.create(user=user, steps=steps, calories=round(steps * 0.04, 1))
            context["logged_steps"] = steps
        else:
            context["logging_error"] = "Could not read a step count. Ask the user for it, e.g. 6000 steps."

    elif intent == "progress_report":
        week_ago = timezone.localdate() - timedelta(days=6)
        context["water_today_ml"] = _water_today(user)
        context["steps_last_7_days"] = (
            StepsLog.objects.filter(user=user, log_date__gte=week_ago)
            .aggregate(total=Sum("steps"))["total"] or 0
        )
        context["weight_kg"] = user.weight_kg
        context["target_weight_kg"] = user.target_weight_kg

    elif intent == "yoga_request":
        yoga_items = Yoga.objects.all()[:3]

        context["yoga_options"] = [
            {
                "name": yoga.name,
                "duration_min": yoga.duration_min,
                "benefits": yoga.benefits,
            }
            for yoga in yoga_items
        ]

    return context


def _water_today(user: User) -> int:
    return (
        WaterLog.objects.filter(user=user, logged_at__date=timezone.localdate())
        .aggregate(total=Sum("amount_ml"))["total"] or 0
    )


def ai_unavailable_message(user: User) -> str:
    """Friendly reply sent when Gemini is not configured or fails."""
    return get_message(
        user,
        en="⚠️ Sorry, I'm having trouble answering right now. Please try again in a few minutes. 🙏",
        hi="⚠️ माफ़ कीजिए, अभी जवाब देने में दिक्कत हो रही है। कृपया कुछ मिनट बाद फिर से कोशिश करें। 🙏",
        gu="⚠️ માફ કરશો, અત્યારે જવાબ આપવામાં તકલીફ છે. કૃપા કરીને થોડી મિનિટ પછી ફરી પ્રયાસ કરો. 🙏",
    )


@csrf_exempt
@require_http_methods(["GET", "POST"])
def whatsapp_webhook(request):
    """
    WhatsApp webhook.

    GET:
        Meta webhook verification.

    POST:
        Handles incoming text messages.
    """

    # ==================================================
    # META WEBHOOK VERIFICATION
    # ==================================================
    if request.method == "GET":
        mode = request.GET.get("hub.mode")
        token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")

        if mode == "subscribe" and token == WHATSAPP_VERIFY_TOKEN:
            return HttpResponse(challenge or "")

        return HttpResponse(
            "Invalid verify token",
            status=403,
        )

    # ==================================================
    # INCOMING WHATSAPP MESSAGE
    # ==================================================
    try:
        data = json.loads(request.body)

        value = data["entry"][0]["changes"][0]["value"]
        message = value["messages"][0]

        from_number = message["from"]

        # Only process text messages for now.
        if message.get("type") != "text":
            return JsonResponse({
                "status": "ignored",
                "reason": "non_text_message",
            })

        text = message["text"]["body"].strip()

        if not text:
            return JsonResponse({
                "status": "ignored",
                "reason": "empty_message",
            })

    except (
        KeyError,
        IndexError,
        TypeError,
        json.JSONDecodeError,
    ):
        # WhatsApp status updates such as sent, delivered and read
        # also arrive on this endpoint.
        return JsonResponse({
            "status": "ignored",
        })

    # ==================================================
    # GET / CREATE USER
    # ==================================================
    user, _ = User.objects.get_or_create(
        phone=from_number
    )

    # ==================================================
    # ONBOARDING OR AI CHAT
    # ==================================================
    intent = "onboarding"

    if not user.onboarded:
        reply = handle_onboarding(
            user=user,
            text=text,
        )

    else:
        intent_data = detect_intent(text)
        intent = intent_data.get("intent", "chat")

        context = build_context(
            intent_data=intent_data,
            user=user,
        )

        try:
            reply = generate_reply(
                text,
                context,
                language=user.language or "en",
            )
        except AIServiceError as exc:
            # Always answer with 200 + a friendly message so Meta does not
            # keep retrying the same webhook and the user is not left hanging.
            logger.error("Gemini reply failed: %s", exc)
            reply = ai_unavailable_message(user)

    # ==================================================
    # SEND REPLY
    # ==================================================
    send_whatsapp_message(
        from_number,
        reply,
    )

    # ==================================================
    # SAVE CHAT HISTORY
    # ==================================================
    ChatHistory.objects.create(
        user=user,
        message=text,
        bot_reply=reply,
        intent=intent,
    )

    return JsonResponse({
        "status": "ok",
    })


def handle_onboarding(user: User, text: str) -> str:
    """
    Professional multilingual WhatsApp onboarding flow for FitAI.

    Flow:
    Language
    -> Name
    -> Age
    -> Weight
    -> Height
    -> Goal
    -> Diet Preference
    -> Activity Level
    -> Target Weight
    -> Workout Time
    -> Health Conditions
    """

    text = text.strip()

    # ==================================================
    # 1. LANGUAGE SELECTION
    # ==================================================
    if user.language is None:
        choice = text.lower()

        lang_map = {
            "1": "en",
            "2": "hi",
            "3": "gu",
            "english": "en",
            "hindi": "hi",
            "gujarati": "gu",
            "gujrati": "gu",
        }

        if choice in lang_map:
            user.language = lang_map[choice]
            user.save()

            if user.language == "gu":
                return (
                    "🎉 *FitAI માં આપનું સ્વાગત છે!*\n\n"
                    "હું તમારો AI Fitness & Wellness Assistant છું. 💪\n\n"
                    "તમારા માટે personalized fitness plan બનાવવા માટે "
                    "થોડી માહિતી જોઈએ.\n\n"
                    "👤 *તમારું નામ શું છે?*\n\n"
                    "👉 Example: *Khushi*"
                )

            if user.language == "hi":
                return (
                    "🎉 *FitAI में आपका स्वागत है!*\n\n"
                    "मैं आपका AI Fitness & Wellness Assistant हूँ। 💪\n\n"
                    "आपके लिए personalized fitness plan बनाने के लिए "
                    "मुझे कुछ जानकारी चाहिए।\n\n"
                    "👤 *आपका नाम क्या है?*\n\n"
                    "👉 Example: *Khushi*"
                )

            return (
                "🎉 *Welcome to FitAI!*\n\n"
                "I'm your AI Fitness & Wellness Assistant. 💪\n\n"
                "I'll ask you a few quick questions to create your "
                "personalized fitness profile.\n\n"
                "👤 *What's your name?*\n\n"
                "👉 Example: *Khushi*"
            )

        return (
            "👋 *Welcome to FitAI*\n\n"
            "Your AI-powered fitness & wellness companion. 💪🌿\n\n"
            "🌐 *Choose your preferred language:*\n\n"
            "1️⃣ English\n"
            "2️⃣ हिंदी\n"
            "3️⃣ ગુજરાતી\n\n"
            "👉 Reply with *1, 2, or 3*"
        )

    # ==================================================
    # 2. NAME
    # ==================================================
    if not user.name:
        if len(text) < 2:
            return get_message(
                user,
                en=(
                    "⚠️ *Please enter your name.*\n\n"
                    "👉 Example: *Khushi*"
                ),
                hi=(
                    "⚠️ *कृपया अपना नाम लिखें।*\n\n"
                    "👉 Example: *Khushi*"
                ),
                gu=(
                    "⚠️ *કૃપા કરીને તમારું નામ લખો.*\n\n"
                    "👉 Example: *Khushi*"
                ),
            )

        user.name = text[:100].strip()
        user.save()

        return get_message(
            user,
            en=(
                f"Nice to meet you, *{user.name}*! 👋\n\n"
                "🎂 *What's your age?*\n\n"
                "👉 Example: *28*"
            ),
            hi=(
                f"आपसे मिलकर अच्छा लगा, *{user.name}*! 👋\n\n"
                "🎂 *आपकी उम्र कितनी है?*\n\n"
                "👉 Example: *28*"
            ),
            gu=(
                f"તમને મળીને આનંદ થયો, *{user.name}*! 👋\n\n"
                "🎂 *તમારી ઉંમર કેટલી છે?*\n\n"
                "👉 Example: *28*"
            ),
        )

    # ==================================================
    # 3. AGE
    # ==================================================
    if user.age is None:
        try:
            age = int(text)

            if age <= 0 or age > 120:
                raise ValueError

            user.age = age
            user.save()

            return get_message(
                user,
                en=(
                    "✅ *Age saved!*\n\n"
                    "⚖️ *What's your current weight?*\n\n"
                    "Enter your weight in kilograms.\n\n"
                    "👉 Example: *72*"
                ),
                hi=(
                    "✅ *उम्र सेव हो गई!*\n\n"
                    "⚖️ *आपका वर्तमान वजन कितना है?*\n\n"
                    "वजन किलोग्राम में लिखें।\n\n"
                    "👉 Example: *72*"
                ),
                gu=(
                    "✅ *ઉંમર સેવ થઈ ગઈ!*\n\n"
                    "⚖️ *તમારું હાલનું વજન કેટલું છે?*\n\n"
                    "વજન કિલોગ્રામમાં લખો.\n\n"
                    "👉 Example: *72*"
                ),
            )

        except ValueError:
            return get_message(
                user,
                en=(
                    "⚠️ *Invalid age.*\n\n"
                    "Please enter numbers only.\n\n"
                    "👉 Example: *28*"
                ),
                hi=(
                    "⚠️ *उम्र सही नहीं है।*\n\n"
                    "केवल नंबर लिखें।\n\n"
                    "👉 Example: *28*"
                ),
                gu=(
                    "⚠️ *ઉંમર માન્ય નથી.*\n\n"
                    "ફક્ત નંબર લખો.\n\n"
                    "👉 Example: *28*"
                ),
            )

    # ==================================================
    # 4. CURRENT WEIGHT
    # ==================================================
    if user.weight_kg is None:
        try:
            weight = float(text)

            if weight <= 0 or weight > 500:
                raise ValueError

            user.weight_kg = weight
            user.save()

            return get_message(
                user,
                en=(
                    "✅ *Weight saved!*\n\n"
                    "📏 *What's your height?*\n\n"
                    "Enter your height in centimeters.\n\n"
                    "👉 Example: *170*"
                ),
                hi=(
                    "✅ *वजन सेव हो गया!*\n\n"
                    "📏 *आपकी लंबाई कितनी है?*\n\n"
                    "सेंटीमीटर में लिखें।\n\n"
                    "👉 Example: *170*"
                ),
                gu=(
                    "✅ *વજન સેવ થઈ ગયું!*\n\n"
                    "📏 *તમારી ઊંચાઈ કેટલી છે?*\n\n"
                    "સેન્ટીમીટરમાં લખો.\n\n"
                    "👉 Example: *170*"
                ),
            )

        except ValueError:
            return get_message(
                user,
                en=(
                    "⚠️ *Invalid weight.*\n\n"
                    "Enter your weight in kilograms.\n\n"
                    "👉 Example: *72*"
                ),
                hi=(
                    "⚠️ *वजन सही नहीं है।*\n\n"
                    "किलोग्राम में वजन लिखें।\n\n"
                    "👉 Example: *72*"
                ),
                gu=(
                    "⚠️ *વજન માન્ય નથી.*\n\n"
                    "કિલોગ્રામમાં વજન લખો.\n\n"
                    "👉 Example: *72*"
                ),
            )

    # ==================================================
    # 5. HEIGHT
    # ==================================================
    if user.height_cm is None:
        try:
            height = float(text)

            if height <= 0 or height > 300:
                raise ValueError

            user.height_cm = height
            user.save()

            return get_message(
                user,
                en=(
                    "✅ *Height saved!*\n\n"
                    "🎯 *What's your main fitness goal?*\n\n"
                    "1️⃣ Lose Weight\n"
                    "2️⃣ Gain Weight\n"
                    "3️⃣ Build Muscle\n"
                    "4️⃣ Maintain Current Weight\n\n"
                    "👉 Reply with *1, 2, 3, or 4*"
                ),
                hi=(
                    "✅ *लंबाई सेव हो गई!*\n\n"
                    "🎯 *आपका मुख्य fitness goal क्या है?*\n\n"
                    "1️⃣ वजन कम करना\n"
                    "2️⃣ वजन बढ़ाना\n"
                    "3️⃣ Muscle Gain\n"
                    "4️⃣ वर्तमान वजन Maintain करना\n\n"
                    "👉 *1, 2, 3 या 4* में reply करें"
                ),
                gu=(
                    "✅ *ઊંચાઈ સેવ થઈ ગઈ!*\n\n"
                    "🎯 *તમારો મુખ્ય fitness goal શું છે?*\n\n"
                    "1️⃣ વજન ઘટાડવું\n"
                    "2️⃣ વજન વધારવું\n"
                    "3️⃣ Muscle Gain\n"
                    "4️⃣ હાલનું વજન Maintain કરવું\n\n"
                    "👉 *1, 2, 3 અથવા 4* reply કરો"
                ),
            )

        except ValueError:
            return get_message(
                user,
                en=(
                    "⚠️ *Enter a valid height.*\n\n"
                    "👉 Example: *170*"
                ),
                hi=(
                    "⚠️ *सही height लिखें।*\n\n"
                    "👉 Example: *170*"
                ),
                gu=(
                    "⚠️ *માન્ય ઊંચાઈ લખો.*\n\n"
                    "👉 Example: *170*"
                ),
            )

    # ==================================================
    # 6. FITNESS GOAL
    # ==================================================
    if user.goal is None:
        goal_map = {
            "1": "weight_loss",
            "2": "weight_gain",
            "3": "muscle_gain",
            "4": "maintenance",
        }

        goal = goal_map.get(
            text.lower(),
            text.lower(),
        )

        if goal not in dict(User.GOAL_CHOICES):
            return get_message(
                user,
                en=(
                    "⚠️ *Please choose a valid goal.*\n\n"
                    "1️⃣ Lose Weight\n"
                    "2️⃣ Gain Weight\n"
                    "3️⃣ Build Muscle\n"
                    "4️⃣ Maintain Weight\n\n"
                    "👉 Reply with *1, 2, 3, or 4*"
                ),
                hi=(
                    "⚠️ *सही option चुनें।*\n\n"
                    "1️⃣ वजन कम करना\n"
                    "2️⃣ वजन बढ़ाना\n"
                    "3️⃣ Muscle Gain\n"
                    "4️⃣ Maintain Weight\n\n"
                    "👉 *1, 2, 3 या 4*"
                ),
                gu=(
                    "⚠️ *યોગ્ય option પસંદ કરો.*\n\n"
                    "1️⃣ વજન ઘટાડવું\n"
                    "2️⃣ વજન વધારવું\n"
                    "3️⃣ Muscle Gain\n"
                    "4️⃣ Maintain Weight\n\n"
                    "👉 *1, 2, 3 અથવા 4*"
                ),
            )

        user.goal = goal
        user.save()

        return get_message(
            user,
            en=(
                "✅ *Goal saved!*\n\n"
                "🥗 *What's your diet preference?*\n\n"
                "1️⃣ Vegetarian\n"
                "2️⃣ Non-Vegetarian\n"
                "3️⃣ Eggetarian\n"
                "4️⃣ Vegan\n\n"
                "👉 Reply with *1, 2, 3, or 4*"
            ),
            hi=(
                "✅ *Goal सेव हो गया!*\n\n"
                "🥗 *आपकी diet preference क्या है?*\n\n"
                "1️⃣ Vegetarian\n"
                "2️⃣ Non-Vegetarian\n"
                "3️⃣ Eggetarian\n"
                "4️⃣ Vegan\n\n"
                "👉 *1, 2, 3 या 4*"
            ),
            gu=(
                "✅ *Goal સેવ થઈ ગયો!*\n\n"
                "🥗 *તમારી diet preference શું છે?*\n\n"
                "1️⃣ Vegetarian\n"
                "2️⃣ Non-Vegetarian\n"
                "3️⃣ Eggetarian\n"
                "4️⃣ Vegan\n\n"
                "👉 *1, 2, 3 અથવા 4*"
            ),
        )

    # ==================================================
    # 7. DIET PREFERENCE
    # ==================================================
    if user.diet_preference is None:
        diet_map = {
            "1": "veg",
            "2": "non_veg",
            "3": "eggetarian",
            "4": "vegan",
        }

        diet = diet_map.get(
            text.lower(),
            text.lower(),
        )

        if diet not in dict(User.DIET_PREFERENCE_CHOICES):
            return get_message(
                user,
                en=(
                    "⚠️ *Choose a valid diet preference.*\n\n"
                    "1️⃣ Vegetarian\n"
                    "2️⃣ Non-Vegetarian\n"
                    "3️⃣ Eggetarian\n"
                    "4️⃣ Vegan\n\n"
                    "👉 Reply with *1, 2, 3, or 4*"
                ),
                hi=(
                    "⚠️ *सही diet option चुनें।*\n\n"
                    "1️⃣ Vegetarian\n"
                    "2️⃣ Non-Vegetarian\n"
                    "3️⃣ Eggetarian\n"
                    "4️⃣ Vegan\n\n"
                    "👉 *1, 2, 3 या 4*"
                ),
                gu=(
                    "⚠️ *યોગ્ય diet option પસંદ કરો.*\n\n"
                    "1️⃣ Vegetarian\n"
                    "2️⃣ Non-Vegetarian\n"
                    "3️⃣ Eggetarian\n"
                    "4️⃣ Vegan\n\n"
                    "👉 *1, 2, 3 અથવા 4*"
                ),
            )

        user.diet_preference = diet
        user.save()

        return get_message(
            user,
            en=(
                "✅ *Diet preference saved!*\n\n"
                "🏃 *How active are you?*\n\n"
                "1️⃣ Sedentary\n"
                "   Little or no exercise\n\n"
                "2️⃣ Lightly Active\n"
                "   Exercise 1–3 days/week\n\n"
                "3️⃣ Moderately Active\n"
                "   Exercise 3–5 days/week\n\n"
                "4️⃣ Very Active\n"
                "   Exercise 6–7 days/week\n\n"
                "👉 Reply with *1, 2, 3, or 4*"
            ),
            hi=(
                "✅ *Diet preference सेव हो गई!*\n\n"
                "🏃 *आप कितने active हैं?*\n\n"
                "1️⃣ Sedentary — बहुत कम exercise\n"
                "2️⃣ Light — 1–3 दिन/week\n"
                "3️⃣ Moderate — 3–5 दिन/week\n"
                "4️⃣ Active — 6–7 दिन/week\n\n"
                "👉 *1, 2, 3 या 4*"
            ),
            gu=(
                "✅ *Diet preference સેવ થઈ ગઈ!*\n\n"
                "🏃 *તમે કેટલા active છો?*\n\n"
                "1️⃣ Sedentary — બહુ ઓછી exercise\n"
                "2️⃣ Light — 1–3 દિવસ/week\n"
                "3️⃣ Moderate — 3–5 દિવસ/week\n"
                "4️⃣ Active — 6–7 દિવસ/week\n\n"
                "👉 *1, 2, 3 અથવા 4*"
            ),
        )

    # ==================================================
    # 8. ACTIVITY LEVEL
    # ==================================================
    if user.activity_level is None:
        activity_map = {
            "1": "sedentary",
            "2": "light",
            "3": "moderate",
            "4": "active",
        }

        activity = activity_map.get(
            text.lower(),
            text.lower(),
        )

        if activity not in dict(User.ACTIVITY_LEVEL_CHOICES):
            return get_message(
                user,
                en=(
                    "⚠️ *Please choose a valid activity level.*\n\n"
                    "👉 Reply with *1, 2, 3, or 4*"
                ),
                hi=(
                    "⚠️ *सही activity level चुनें।*\n\n"
                    "👉 *1, 2, 3 या 4* में reply करें।"
                ),
                gu=(
                    "⚠️ *યોગ્ય activity level પસંદ કરો.*\n\n"
                    "👉 *1, 2, 3 અથવા 4* reply કરો."
                ),
            )

        user.activity_level = activity
        user.save()

        return get_message(
            user,
            en=(
                "✅ *Activity level saved!*\n\n"
                "🏆 *What's your target weight?*\n\n"
                "Enter your target weight in kilograms.\n\n"
                "👉 Example: *65*"
            ),
            hi=(
                "✅ *Activity level सेव हो गया!*\n\n"
                "🏆 *आपका target weight कितना है?*\n\n"
                "👉 Example: *65 kg*"
            ),
            gu=(
                "✅ *Activity level સેવ થઈ ગયો!*\n\n"
                "🏆 *તમારું target weight કેટલું છે?*\n\n"
                "👉 Example: *65 kg*"
            ),
        )

    # ==================================================
    # 9. TARGET WEIGHT
    # ==================================================
    if user.target_weight_kg is None:
        try:
            target_weight = float(text)

            if target_weight <= 0 or target_weight > 500:
                raise ValueError

            user.target_weight_kg = target_weight
            user.save()

            return get_message(
                user,
                en=(
                    "✅ *Target weight saved!*\n\n"
                    "⏰ *What's your preferred workout time?*\n\n"
                    "Use 24-hour HH:MM format.\n\n"
                    "🌅 Morning: *07:00*\n"
                    "🌙 Evening: *18:30*"
                ),
                hi=(
                    "✅ *Target weight सेव हो गया!*\n\n"
                    "⏰ *Workout के लिए आपका preferred time क्या है?*\n\n"
                    "24-hour HH:MM format का उपयोग करें।\n\n"
                    "🌅 *07:00*\n"
                    "🌙 *18:30*"
                ),
                gu=(
                    "✅ *Target weight સેવ થઈ ગયું!*\n\n"
                    "⏰ *Workout માટે તમારો preferred time શું છે?*\n\n"
                    "24-hour HH:MM format વાપરો.\n\n"
                    "🌅 *07:00*\n"
                    "🌙 *18:30*"
                ),
            )

        except ValueError:
            return get_message(
                user,
                en=(
                    "⚠️ *Enter a valid target weight.*\n\n"
                    "👉 Example: *65*"
                ),
                hi=(
                    "⚠️ *सही target weight लिखें।*\n\n"
                    "👉 Example: *65*"
                ),
                gu=(
                    "⚠️ *માન્ય target weight લખો.*\n\n"
                    "👉 Example: *65*"
                ),
            )

    # ==================================================
    # 10. WORKOUT TIME
    # ==================================================
    if user.preferred_workout_time is None:
        try:
            hh, mm = text.split(":")
            hh = int(hh)
            mm = int(mm)

            if hh < 0 or hh > 23 or mm < 0 or mm > 59:
                raise ValueError

            user.preferred_workout_time = time_cls(
                hh,
                mm,
            )
            user.save()

            return get_message(
                user,
                en=(
                    "✅ *Workout time saved!*\n\n"
                    "❤️ *Do you have any health conditions?*\n\n"
                    "1️⃣ None\n"
                    "2️⃣ Diabetes\n"
                    "3️⃣ High Blood Pressure\n"
                    "4️⃣ Thyroid\n"
                    "5️⃣ Heart Condition\n"
                    "6️⃣ Joint / Knee Pain\n"
                    "7️⃣ Other\n\n"
                    "You can select multiple conditions.\n\n"
                    "👉 Example: *2,6*\n"
                    "👉 If none: *1*"
                ),
                hi=(
                    "✅ *Workout time सेव हो गया!*\n\n"
                    "❤️ *क्या आपको कोई health condition है?*\n\n"
                    "1️⃣ कोई नहीं\n"
                    "2️⃣ Diabetes\n"
                    "3️⃣ High BP\n"
                    "4️⃣ Thyroid\n"
                    "5️⃣ Heart Condition\n"
                    "6️⃣ Joint / Knee Pain\n"
                    "7️⃣ Other\n\n"
                    "👉 Multiple के लिए: *2,6*\n"
                    "👉 कोई नहीं: *1*"
                ),
                gu=(
                    "✅ *Workout time સેવ થઈ ગયો!*\n\n"
                    "❤️ *તમને કોઈ health condition છે?*\n\n"
                    "1️⃣ કોઈ નહીં\n"
                    "2️⃣ Diabetes\n"
                    "3️⃣ High BP\n"
                    "4️⃣ Thyroid\n"
                    "5️⃣ Heart Condition\n"
                    "6️⃣ Joint / Knee Pain\n"
                    "7️⃣ Other\n\n"
                    "👉 Multiple હોય તો: *2,6*\n"
                    "👉 કોઈ નહીં હોય તો: *1*"
                ),
            )

        except (ValueError, AttributeError):
            return get_message(
                user,
                en=(
                    "⚠️ *Invalid time format.*\n\n"
                    "Use HH:MM format.\n\n"
                    "👉 Example: *07:00* or *18:30*"
                ),
                hi=(
                    "⚠️ *Time format सही नहीं है।*\n\n"
                    "👉 Example: *07:00* or *18:30*"
                ),
                gu=(
                    "⚠️ *Time format માન્ય નથી.*\n\n"
                    "👉 Example: *07:00* or *18:30*"
                ),
            )

    # ==================================================
    # 11. HEALTH CONDITIONS
    # ==================================================
    if not user.health_conditions:
        condition_map = {
            "1": "none",
            "2": "diabetes",
            "3": "high_bp",
            "4": "thyroid",
            "5": "heart",
            "6": "joint_pain",
            "7": "other",
        }

        choices = [
            item.strip()
            for item in text.split(",")
            if item.strip()
        ]

        # Reject invalid options instead of silently ignoring them.
        if (
            not choices
            or any(choice not in condition_map for choice in choices)
        ):
            return health_condition_error(user)

        conditions = [
            condition_map[choice]
            for choice in choices
        ]

        # Remove duplicate selections.
        conditions = list(dict.fromkeys(conditions))

        # "None" cannot be selected together with another condition.
        if "none" in conditions and len(conditions) > 1:
            return get_message(
                user,
                en=(
                    "⚠️ *Please check your selection.*\n\n"
                    "*None* cannot be selected with another condition.\n\n"
                    "👉 Reply *1* for None\n"
                    "or\n"
                    "👉 Example: *2,6*"
                ),
                hi=(
                    "⚠️ *Selection सही नहीं है।*\n\n"
                    "*None* को दूसरी condition के साथ select नहीं कर सकते।\n\n"
                    "👉 None: *1*\n"
                    "👉 Multiple: *2,6*"
                ),
                gu=(
                    "⚠️ *Selection યોગ્ય નથી.*\n\n"
                    "*None* ને બીજી condition સાથે પસંદ કરી શકાતું નથી.\n\n"
                    "👉 None: *1*\n"
                    "👉 Multiple: *2,6*"
                ),
            )

        user.health_conditions = conditions
        user.onboarded = True
        user.save()

        return get_message(
            user,
            en=(
                f"🎉 *Profile Complete, {user.name}!*\n\n"
                "Your FitAI health profile has been saved successfully. ✅\n\n"
                "I'm now ready to give you personalized guidance based on "
                "your goal, diet preference and activity level.\n\n"
                "━━━━━━━━━━━━━━━━━━\n\n"
                "💪 *What I can help you with*\n\n"
                "🏋️ Personalized Workouts\n"
                "🥗 Diet & Meal Suggestions\n"
                "🧘 Yoga Recommendations\n"
                "🎯 Goal-Based Fitness Guidance\n"
                "📊 Healthy Lifestyle Support\n\n"
                "━━━━━━━━━━━━━━━━━━\n\n"
                "💬 *Try asking:*\n\n"
                '• "Give me today\'s workout"\n'
                '• "Give me my diet plan"\n'
                '• "Suggest yoga for today"\n'
                '• "What should I eat for dinner?"\n\n'
                "🔥 *Let's begin your fitness journey!*"
            ),
            hi=(
                f"🎉 *Profile Complete, {user.name}!*\n\n"
                "आपकी FitAI health profile successfully save हो गई है। ✅\n\n"
                "अब मैं आपके goal और profile के आधार पर personalized "
                "fitness guidance दे सकता हूँ।\n\n"
                "🏋️ Workout Plan\n"
                "🥗 Diet Suggestions\n"
                "🧘 Yoga\n"
                "🎯 Goal Guidance\n\n"
                "💬 पूछकर देखें:\n"
                '• "आज का workout बताओ"\n'
                '• "आज का diet plan दो"\n'
                '• "आज कौन सा yoga करूँ?"\n\n'
                "🔥 *आपकी fitness journey शुरू करते हैं!*"
            ),
            gu=(
                f"🎉 *Profile Complete, {user.name}!*\n\n"
                "તમારી FitAI health profile સફળતાપૂર્વક save થઈ ગઈ છે. ✅\n\n"
                "હવે હું તમારા goal અને profile પ્રમાણે personalized "
                "fitness guidance આપી શકું છું.\n\n"
                "🏋️ Personalized Workout\n"
                "🥗 Diet Suggestions\n"
                "🧘 Yoga Recommendations\n"
                "🎯 Goal Based Guidance\n\n"
                "💬 મને પૂછો:\n"
                '• "આજનું workout આપો"\n'
                '• "આજનો diet plan આપો"\n'
                '• "આજે કયો yoga કરું?"\n'
                '• "Dinner માં શું ખાઉં?"\n\n'
                "🔥 *ચાલો તમારી fitness journey શરૂ કરીએ!*"
            ),
        )

    return get_message(
        user,
        en=(
            f"👋 *Welcome back, {user.name}!*\n\n"
            "How can I help you today? 💪"
        ),
        hi=(
            f"👋 *Welcome back, {user.name}!*\n\n"
            "आज मैं आपकी कैसे मदद कर सकता हूँ? 💪"
        ),
        gu=(
            f"👋 *Welcome back, {user.name}!*\n\n"
            "આજે હું તમને કેવી રીતે મદદ કરી શકું? 💪"
        ),
    )


def get_message(
    user: User,
    en: str,
    hi: str,
    gu: str,
) -> str:
    """Return a WhatsApp message in the user's selected language."""
    messages = {
        "en": en,
        "hi": hi,
        "gu": gu,
    }

    return messages.get(
        user.language or "en",
        en,
    )


def health_condition_error(user: User) -> str:
    """Return the health-condition selection error message."""
    return get_message(
        user,
        en=(
            "⚠️ *Please choose a valid option.*\n\n"
            "1️⃣ None\n"
            "2️⃣ Diabetes\n"
            "3️⃣ High Blood Pressure\n"
            "4️⃣ Thyroid\n"
            "5️⃣ Heart Condition\n"
            "6️⃣ Joint / Knee Pain\n"
            "7️⃣ Other\n\n"
            "👉 Example: *1* or *2,6*"
        ),
        hi=(
            "⚠️ *सही option चुनें।*\n\n"
            "1️⃣ कोई नहीं\n"
            "2️⃣ Diabetes\n"
            "3️⃣ High BP\n"
            "4️⃣ Thyroid\n"
            "5️⃣ Heart Condition\n"
            "6️⃣ Joint / Knee Pain\n"
            "7️⃣ Other\n\n"
            "👉 Example: *1* or *2,6*"
        ),
        gu=(
            "⚠️ *યોગ્ય option પસંદ કરો.*\n\n"
            "1️⃣ કોઈ નહીં\n"
            "2️⃣ Diabetes\n"
            "3️⃣ High BP\n"
            "4️⃣ Thyroid\n"
            "5️⃣ Heart Condition\n"
            "6️⃣ Joint / Knee Pain\n"
            "7️⃣ Other\n\n"
            "👉 Example: *1* અથવા *2,6*"
        ),
    )