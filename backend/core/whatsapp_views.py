import os
import json
import requests

from dotenv import load_dotenv

from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import (
    User,
    ChatHistory,
    Exercise,
    Yoga,
    DietPlan,
)

from .ai_service import detect_intent, generate_reply


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()


# =========================================================
# WHATSAPP CONFIG
# =========================================================

WHATSAPP_VERIFY_TOKEN = os.getenv(
    "WHATSAPP_VERIFY_TOKEN",
    "fitai_verify_123",
)

WHATSAPP_TOKEN = os.getenv(
    "WHATSAPP_ACCESS_TOKEN"
)

WHATSAPP_PHONE_ID = os.getenv(
    "WHATSAPP_PHONE_NUMBER_ID"
)


# =========================================================
# DEBUG CONFIG
# =========================================================

print(
    "WHATSAPP_VERIFY_TOKEN EXISTS:",
    bool(WHATSAPP_VERIFY_TOKEN),
    flush=True,
)

print(
    "WHATSAPP_ACCESS_TOKEN EXISTS:",
    bool(WHATSAPP_TOKEN),
    flush=True,
)

print(
    "WHATSAPP_PHONE_NUMBER_ID:",
    WHATSAPP_PHONE_ID,
    flush=True,
)


# =========================================================
# PROFESSIONAL WHATSAPP MESSAGES
# =========================================================

def get_welcome_message():
    return (
        "👋 *Welcome to FitAI Coach!*\n\n"
        "Your personal AI-powered health & fitness assistant.\n\n"
        "I'll help you with:\n"
        "🥗 Diet guidance\n"
        "🏋️ Exercise plans\n"
        "🧘 Yoga guidance\n\n"
        "Let's create your profile first.\n\n"
        "👤 *What is your name?*\n\n"
        "Example: *Khushi Patel*"
    )


def get_main_menu(user):
    name = user.name or "there"

    return (
        f"Hello *{name}* 👋\n\n"
        "How can I help you today?\n\n"
        "1️⃣ *Diet Plan*\n"
        "2️⃣ *Exercise Plan*\n"
        "3️⃣ *Yoga Plan*\n\n"
        "Reply with *1, 2, or 3*.\n\n"
        "You can also type your question directly."
    )


def get_goal_menu():
    return (
        "🎯 *Please select your fitness goal:*\n\n"
        "1️⃣ Weight Loss\n"
        "2️⃣ Weight Gain\n"
        "3️⃣ Muscle Gain\n\n"
        "Reply with *1, 2, or 3*."
    )


# =========================================================
# SEND WHATSAPP MESSAGE
# =========================================================

def send_whatsapp_message(to: str, text: str):
    """
    Send plain text WhatsApp message
    through Meta WhatsApp Cloud API.
    """

    print(
        "========== SEND WHATSAPP ==========",
        flush=True,
    )

    print(
        "TO:",
        to,
        flush=True,
    )

    print(
        "TEXT:",
        text,
        flush=True,
    )

    print(
        "TOKEN EXISTS:",
        bool(WHATSAPP_TOKEN),
        flush=True,
    )

    print(
        "PHONE ID:",
        WHATSAPP_PHONE_ID,
        flush=True,
    )

    if not WHATSAPP_TOKEN:
        print(
            "❌ WHATSAPP_ACCESS_TOKEN missing",
            flush=True,
        )
        return None

    if not WHATSAPP_PHONE_ID:
        print(
            "❌ WHATSAPP_PHONE_NUMBER_ID missing",
            flush=True,
        )
        return None

    url = (
        f"https://graph.facebook.com/"
        f"v20.0/{WHATSAPP_PHONE_ID}/messages"
    )

    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {
            "body": text
        },
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=15,
        )

        print(
            "META STATUS:",
            response.status_code,
            flush=True,
        )

        print(
            "META RESPONSE:",
            response.text,
            flush=True,
        )

        if response.status_code >= 400:
            print(
                "❌ Meta WhatsApp send failed",
                flush=True,
            )
            return None

        print(
            "✅ WhatsApp message sent",
            flush=True,
        )

        return response.json()

    except requests.RequestException as error:
        print(
            "❌ WHATSAPP REQUEST ERROR:",
            repr(error),
            flush=True,
        )

        return None


# =========================================================
# BUILD AI CONTEXT
# =========================================================

def build_context(intent_data: dict, user: User) -> dict:

    intent = intent_data.get("intent")

    context = {
        "user_name": user.name,
        "user_goal": user.goal,
        "user_age": user.age,
        "user_weight_kg": user.weight_kg,
        "user_height_cm": user.height_cm,
    }

    # -----------------------------------------------------
    # DIET
    # -----------------------------------------------------

    if intent == "diet_request":

        plans = DietPlan.objects.filter(
            category=user.goal or "weight_loss"
        )[:3]

        context["diet_options"] = [
            {
                "name": plan.name,
                "calories": plan.calories,
                "meal_type": plan.meal_type,
            }
            for plan in plans
        ]

    # -----------------------------------------------------
    # EXERCISE
    # -----------------------------------------------------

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

    # -----------------------------------------------------
    # YOGA
    # -----------------------------------------------------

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


# =========================================================
# WHATSAPP WEBHOOK
# =========================================================

@csrf_exempt
@require_http_methods(["GET", "POST"])
def whatsapp_webhook(request):

    print(
        "========== WEBHOOK HIT ==========",
        flush=True,
    )

    print(
        "METHOD:",
        request.method,
        flush=True,
    )

    # =====================================================
    # META WEBHOOK VERIFICATION
    # =====================================================

    if request.method == "GET":

        mode = request.GET.get(
            "hub.mode"
        )

        received_token = request.GET.get(
            "hub.verify_token"
        )

        challenge = request.GET.get(
            "hub.challenge"
        )

        print(
            "MODE:",
            mode,
            flush=True,
        )

        print(
            "TOKEN MATCH:",
            received_token == WHATSAPP_VERIFY_TOKEN,
            flush=True,
        )

        if (
            mode == "subscribe"
            and received_token == WHATSAPP_VERIFY_TOKEN
        ):
            print(
                "✅ WEBHOOK VERIFIED",
                flush=True,
            )

            return HttpResponse(
                challenge,
                status=200,
            )

        print(
            "❌ INVALID VERIFY TOKEN",
            flush=True,
        )

        return HttpResponse(
            "Invalid verify token",
            status=403,
        )

    # =====================================================
    # INCOMING WHATSAPP POST
    # =====================================================

    raw_body = request.body.decode(
        "utf-8"
    )

    print(
        "RAW BODY:",
        raw_body,
        flush=True,
    )

    try:
        data = json.loads(
            raw_body
        )

        value = (
            data["entry"][0]
            ["changes"][0]
            ["value"]
        )

        messages = value.get(
            "messages"
        )

        # -------------------------------------------------
        # STATUS UPDATE
        # sent / delivered / read
        # -------------------------------------------------

        if not messages:
            print(
                "ℹ️ Status webhook ignored",
                flush=True,
            )

            return JsonResponse({
                "status": "ignored"
            })

        message = messages[0]

        from_number = message.get(
            "from"
        )

        message_type = message.get(
            "type"
        )

        print(
            "MESSAGE TYPE:",
            message_type,
            flush=True,
        )

        # -------------------------------------------------
        # TEXT ONLY FOR NOW
        # -------------------------------------------------

        if message_type != "text":

            reply = (
                "Thanks for your message. 🙏\n\n"
                "Currently I can understand text messages only.\n"
                "Please type your question."
            )

            send_whatsapp_message(
                from_number,
                reply,
            )

            return JsonResponse({
                "status": "ok",
                "reason": "non_text_message",
            })

        text = (
            message
            .get("text", {})
            .get("body", "")
            .strip()
        )

        if not from_number or not text:

            return JsonResponse({
                "status": "ignored"
            })

        print(
            "✅ FROM:",
            from_number,
            flush=True,
        )

        print(
            "✅ MESSAGE:",
            text,
            flush=True,
        )

    except (
        KeyError,
        IndexError,
        json.JSONDecodeError,
    ) as error:

        print(
            "❌ WEBHOOK PARSE ERROR:",
            repr(error),
            flush=True,
        )

        return JsonResponse({
            "status": "ignored",
            "reason": str(error),
        })

    # =====================================================
    # USER PROCESSING
    # =====================================================

    try:

        user, created = User.objects.get_or_create(
            phone=from_number
        )

        print(
            "USER ID:",
            user.id,
            flush=True,
        )

        print(
            "USER CREATED:",
            created,
            flush=True,
        )

        # =================================================
        # ONBOARDING
        # =================================================

        if not user.onboarded:

            reply = handle_onboarding(
                user=user,
                text=text,
                is_new_user=created,
            )

        # =================================================
        # EXISTING USER
        # =================================================

        else:

            clean_text = text.strip().lower()

            # ---------------------------------------------
            # MAIN MENU
            # ---------------------------------------------

            if clean_text in [
                "menu",
                "main menu",
                "home",
                "start",
            ]:
                reply = get_main_menu(
                    user
                )

            else:

                # -----------------------------------------
                # NUMBER MENU MAPPING
                # Saves one Gemini intent API request
                # -----------------------------------------

                menu_mapping = {
                    "1": {
                        "intent": "diet_request"
                    },
                    "2": {
                        "intent": "exercise_request"
                    },
                    "3": {
                        "intent": "yoga_request"
                    },
                }

                if clean_text in menu_mapping:

                    intent_data = menu_mapping[
                        clean_text
                    ]

                    print(
                        "📋 MENU INTENT:",
                        intent_data,
                        flush=True,
                    )

                else:

                    # -------------------------------------
                    # FREE-FORM USER MESSAGE
                    # -------------------------------------

                    print(
                        "🤖 DETECTING INTENT...",
                        flush=True,
                    )

                    try:
                        intent_data = detect_intent(
                            text
                        )

                        print(
                            "INTENT:",
                            intent_data,
                            flush=True,
                        )

                    except Exception as ai_error:

                        print(
                            "❌ INTENT AI ERROR:",
                            repr(ai_error),
                            flush=True,
                        )

                        reply = (
                            "⚠️ Our AI assistant is temporarily busy.\n\n"
                            "You can still use the menu:\n\n"
                            "1️⃣ Diet Plan\n"
                            "2️⃣ Exercise Plan\n"
                            "3️⃣ Yoga Plan\n\n"
                            "Reply with *1, 2, or 3*."
                        )

                        send_result = send_whatsapp_message(
                            from_number,
                            reply,
                        )

                        ChatHistory.objects.create(
                            user=user,
                            message=text,
                            bot_reply=reply,
                        )

                        return JsonResponse({
                            "status": "ok",
                            "ai": "fallback",
                            "send_result": bool(send_result),
                        })

                # -----------------------------------------
                # BUILD DATABASE CONTEXT
                # -----------------------------------------

                context = build_context(
                    intent_data,
                    user,
                )

                # -----------------------------------------
                # GENERATE AI REPLY
                # -----------------------------------------

                try:
                    reply = generate_reply(
                        text,
                        context,
                        language=(
                            user.language or "en"
                        ),
                    )

                except Exception as ai_error:

                    print(
                        "❌ REPLY AI ERROR:",
                        repr(ai_error),
                        flush=True,
                    )

                    reply = (
                        "⚠️ Our AI assistant is temporarily busy.\n\n"
                        "Please try again shortly, or choose:\n\n"
                        "1️⃣ Diet Plan\n"
                        "2️⃣ Exercise Plan\n"
                        "3️⃣ Yoga Plan"
                    )

        # =================================================
        # SEND RESPONSE
        # =================================================

        print(
            "🤖 BOT REPLY:",
            reply,
            flush=True,
        )

        send_result = send_whatsapp_message(
            from_number,
            reply,
        )

        print(
            "SEND RESULT:",
            send_result,
            flush=True,
        )

        # =================================================
        # SAVE CHAT HISTORY
        # =================================================

        ChatHistory.objects.create(
            user=user,
            message=text,
            bot_reply=reply,
        )

        return JsonResponse({
            "status": "ok"
        })

    except Exception as error:

        print(
            "❌ WEBHOOK PROCESS ERROR:",
            repr(error),
            flush=True,
        )

        # Meta webhook should ideally receive 200
        # even if internal processing has an issue.
        return JsonResponse({
            "status": "error",
            "message": str(error),
        })


# =========================================================
# USER ONBOARDING
# =========================================================

def handle_onboarding(
    user: User,
    text: str,
    is_new_user: bool = False,
) -> str:

    """
    Professional FitAI onboarding.

    Flow:
    Name
      ↓
    Age
      ↓
    Weight
      ↓
    Height
      ↓
    Goal
      ↓
    Main Menu
    """

    text = text.strip()

    # =====================================================
    # STEP 0 — NEW USER
    # DON'T SAVE "Hi" AS NAME
    # =====================================================

    if is_new_user:

        return get_welcome_message()

    # =====================================================
    # STEP 1 — NAME
    # =====================================================

    if not user.name:

        name = text.strip()

        # Basic name validation
        if (
            len(name) < 2
            or len(name) > 100
            or name.isdigit()
        ):
            return (
                "⚠️ Please enter your valid name.\n\n"
                "Example: *Khushi Patel*"
            )

        # Avoid saving greetings as name
        greetings = {
            "hi",
            "hello",
            "hey",
            "hii",
            "hiii",
            "namaste",
            "start",
        }

        if name.lower() in greetings:
            return (
                "👤 *Please tell me your name first.*\n\n"
                "Example: *Khushi Patel*"
            )

        user.name = name.title()

        user.save(
            update_fields=["name"]
        )

        return (
            f"Nice to meet you, *{user.name}*! 😊\n\n"
            "🎂 *What is your age?*\n\n"
            "Please enter your age in years.\n"
            "Example: *28*"
        )

    # =====================================================
    # STEP 2 — AGE
    # =====================================================

    if user.age is None:

        try:
            age = int(
                text
            )

            if age < 10 or age > 100:
                return (
                    "⚠️ Please enter a valid age "
                    "between 10 and 100.\n\n"
                    "Example: *28*"
                )

            user.age = age

            user.save(
                update_fields=["age"]
            )

            return (
                "✅ Age saved successfully.\n\n"
                "⚖️ *What is your current weight?*\n\n"
                "Please enter your weight in kg.\n"
                "Example: *70*"
            )

        except ValueError:

            return (
                "⚠️ Please enter your age "
                "as a number.\n\n"
                "Example: *28*"
            )

    # =====================================================
    # STEP 3 — WEIGHT
    # =====================================================

    if user.weight_kg is None:

        try:
            weight = float(
                text
            )

            if (
                weight < 20
                or weight > 300
            ):
                return (
                    "⚠️ Please enter a valid weight.\n\n"
                    "Example: *70*"
                )

            user.weight_kg = weight

            user.save(
                update_fields=["weight_kg"]
            )

            return (
                "✅ Weight saved successfully.\n\n"
                "📏 *What is your height?*\n\n"
                "Please enter your height in cm.\n"
                "Example: *170*"
            )

        except ValueError:

            return (
                "⚠️ Please enter your weight "
                "as a number in kg.\n\n"
                "Example: *70*"
            )

    # =====================================================
    # STEP 4 — HEIGHT
    # =====================================================

    if user.height_cm is None:

        try:
            height = float(
                text
            )

            if (
                height < 80
                or height > 250
            ):
                return (
                    "⚠️ Please enter a valid height.\n\n"
                    "Example: *170*"
                )

            user.height_cm = height

            user.save(
                update_fields=["height_cm"]
            )

            return get_goal_menu()

        except ValueError:

            return (
                "⚠️ Please enter your height "
                "as a number in cm.\n\n"
                "Example: *170*"
            )

    # =====================================================
    # STEP 5 — FITNESS GOAL
    # =====================================================

    if not user.goal:

        clean_goal = text.lower().strip()

        goal_mapping = {
            # Number options
            "1": "weight_loss",
            "2": "weight_gain",
            "3": "muscle_gain",

            # Text options
            "weight loss": "weight_loss",
            "weight_loss": "weight_loss",

            "weight gain": "weight_gain",
            "weight_gain": "weight_gain",

            "muscle gain": "muscle_gain",
            "muscle_gain": "muscle_gain",
        }

        selected_goal = goal_mapping.get(
            clean_goal
        )

        if not selected_goal:

            return (
                "⚠️ *Please select a valid option.*\n\n"
                "1️⃣ Weight Loss\n"
                "2️⃣ Weight Gain\n"
                "3️⃣ Muscle Gain\n\n"
                "Reply with *1, 2, or 3*."
            )

        user.goal = selected_goal
        user.onboarded = True

        user.save(
            update_fields=[
                "goal",
                "onboarded",
            ]
        )

        goal_labels = {
            "weight_loss": "Weight Loss",
            "weight_gain": "Weight Gain",
            "muscle_gain": "Muscle Gain",
        }

        return (
            "🎉 *Profile Created Successfully!*\n\n"
            f"👤 Name: *{user.name}*\n"
            f"🎂 Age: *{user.age} years*\n"
            f"⚖️ Weight: *{user.weight_kg:g} kg*\n"
            f"📏 Height: *{user.height_cm:g} cm*\n"
            f"🎯 Goal: *{goal_labels[selected_goal]}*\n\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "✨ *What would you like to do?*\n\n"
            "1️⃣ *Diet Plan*\n"
            "2️⃣ *Exercise Plan*\n"
            "3️⃣ *Yoga Plan*\n\n"
            "Reply with *1, 2, or 3*.\n\n"
            "You can type *menu* anytime to see these options."
        )

    # =====================================================
    # FALLBACK
    # =====================================================

    return get_main_menu(
        user
    )