"""
Seeds realistic dummy data into every FitAI Coach table.

Usage:
    python manage.py seed_data          # adds data (skips if already present)
    python manage.py seed_data --reset  # wipes all core tables first, then reseeds
"""
import random
from datetime import time, date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import (
    User, Exercise, Yoga, DietPlan, WaterLog, StepsLog,
    Reminder, ChatHistory, Report,
)


class Command(BaseCommand):
    help = "Seed the database with dummy data for development/testing"

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Delete existing data first')

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Clearing existing data...')
            for model in [Report, ChatHistory, Reminder, StepsLog, WaterLog,
                          DietPlan, Yoga, Exercise, User]:
                model.objects.all().delete()

        self.seed_exercises()
        self.seed_yoga()
        self.seed_diet_plans()
        users = self.seed_users()
        self.seed_logs_and_reminders(users)
        self.seed_chat_and_reports(users)

        self.stdout.write(self.style.SUCCESS('✅ Dummy data seeded successfully.'))
        self.stdout.write(f"Users: {User.objects.count()}")
        self.stdout.write(f"Exercises: {Exercise.objects.count()}")
        self.stdout.write(f"Yoga: {Yoga.objects.count()}")
        self.stdout.write(f"Diet Plans: {DietPlan.objects.count()}")
        self.stdout.write(f"Water Logs: {WaterLog.objects.count()}")
        self.stdout.write(f"Steps Logs: {StepsLog.objects.count()}")
        self.stdout.write(f"Reminders: {Reminder.objects.count()}")
        self.stdout.write(f"Chat History: {ChatHistory.objects.count()}")
        self.stdout.write(f"Reports: {Report.objects.count()}")

    # ---------- EXERCISES ----------
    def seed_exercises(self):
        if Exercise.objects.exists():
            self.stdout.write('Exercises already exist, skipping.')
            return
        data = [
            ("Squats", "weight_loss", "beginner", 150,
             ["Stand with feet hip-width apart", "Bend knees, lower hips back", "Keep chest up", "Push back up to start"],
             ["Leg strength", "Fat burning"]),
            ("Push-ups", "home_workout", "beginner", 100,
             ["Start in plank position", "Lower chest to floor", "Push back up", "Keep core tight"],
             ["Upper body strength", "Core stability"]),
            ("Jumping Jacks", "weight_loss", "beginner", 120,
             ["Stand straight, arms at sides", "Jump feet out while raising arms", "Jump back to start", "Repeat quickly"],
             ["Cardio", "Full body warm-up"]),
            ("Lunges", "weight_loss", "intermediate", 130,
             ["Step forward with one leg", "Lower hips until both knees at 90°", "Push back to start", "Alternate legs"],
             ["Leg strength", "Balance"]),
            ("Deadlifts", "muscle_gain", "advanced", 180,
             ["Stand with feet hip-width, bar on floor", "Hinge at hips, grip bar", "Lift by driving through heels", "Lower with control"],
             ["Posterior chain strength", "Full body power"]),
            ("Bench Press", "muscle_gain", "intermediate", 160,
             ["Lie on bench, grip bar shoulder-width", "Lower bar to chest", "Press back up", "Keep feet planted"],
             ["Chest strength", "Upper body mass"]),
            ("Plank", "home_workout", "beginner", 60,
             ["Forearms and toes on floor", "Keep body in straight line", "Engage core", "Hold position"],
             ["Core strength", "Posture"]),
            ("Mountain Climbers", "weight_loss", "intermediate", 140,
             ["Start in plank", "Drive one knee to chest", "Switch legs quickly", "Keep hips low"],
             ["Cardio", "Core"]),
            ("Chair Stand", "senior_citizen", "beginner", 40,
             ["Sit at edge of sturdy chair", "Stand up without using hands", "Sit back down slowly", "Repeat"],
             ["Leg strength", "Balance", "Fall prevention"]),
            ("Wall Push-ups", "senior_citizen", "beginner", 30,
             ["Stand arm's length from wall", "Place hands on wall at shoulder height", "Bend elbows, lean in", "Push back"],
             ["Upper body strength", "Low impact"]),
            ("Bicep Curls", "muscle_gain", "beginner", 80,
             ["Hold dumbbells at sides", "Curl weights to shoulders", "Lower slowly", "Keep elbows fixed"],
             ["Arm strength", "Muscle definition"]),
            ("Burpees", "weight_loss", "advanced", 200,
             ["Squat down, hands on floor", "Jump feet back to plank", "Do a push-up", "Jump feet in, jump up"],
             ["Full body cardio", "High calorie burn"]),
        ]
        for name, cat, diff, cal, steps, benefits in data:
            Exercise.objects.create(
                name=name, category=cat, difficulty=diff, calories_burn=cal,
                description=f"{name} — a {diff}-level {cat.replace('_', ' ')} exercise.",
                steps=steps, benefits=benefits,
                image_url=f"https://example.com/images/exercises/{name.lower().replace(' ', '-')}.jpg",
            )
        self.stdout.write(f"Created {len(data)} exercises.")

    # ---------- YOGA ----------
    def seed_yoga(self):
        if Yoga.objects.exists():
            self.stdout.write('Yoga already exists, skipping.')
            return
        data = [
            ("Surya Namaskar", "weight_loss", 15, ["Full body warm-up", "Boosts metabolism"],
             ["Stand in mountain pose", "Raise arms, arch back", "Forward fold", "Step back to plank", "Lower down, cobra pose", "Downward dog", "Return to standing"]),
            ("Child's Pose", "stress_relief", 5, ["Calms the mind", "Releases lower back tension"],
             ["Kneel on mat", "Sit back on heels", "Fold forward, arms extended", "Breathe deeply"]),
            ("Cat-Cow Stretch", "back_pain", 8, ["Improves spine flexibility", "Relieves back tension"],
             ["Start on hands and knees", "Inhale, drop belly (cow)", "Exhale, round spine (cat)", "Repeat slowly"]),
            ("Downward Dog", "flexibility", 5, ["Stretches hamstrings", "Strengthens arms"],
             ["Start on all fours", "Lift hips up and back", "Straighten legs and arms", "Hold and breathe"]),
            ("Padmasana Meditation", "meditation", 20, ["Reduces stress", "Improves focus"],
             ["Sit cross-legged", "Rest hands on knees", "Close eyes", "Focus on breath"]),
            ("Bhujangasana (Cobra)", "back_pain", 6, ["Strengthens spine", "Opens chest"],
             ["Lie on stomach", "Place palms under shoulders", "Lift chest up", "Hold and release"]),
            ("Warrior II", "weight_loss", 10, ["Builds leg strength", "Improves stamina"],
             ["Step feet wide apart", "Turn one foot out 90°", "Bend front knee", "Extend arms parallel to floor"]),
            ("Legs Up The Wall", "stress_relief", 10, ["Reduces swelling", "Calms nervous system"],
             ["Sit sideways next to wall", "Swing legs up the wall", "Lie back", "Relax and breathe"]),
            ("Seated Forward Bend", "flexibility", 7, ["Stretches spine and hamstrings", "Calms mind"],
             ["Sit with legs extended", "Hinge at hips, reach forward", "Hold ankles or shins", "Breathe and relax"]),
            ("Pranayama Breathing", "meditation", 12, ["Improves lung capacity", "Reduces anxiety"],
             ["Sit comfortably", "Inhale deeply through nose", "Hold briefly", "Exhale slowly through nose"]),
        ]
        for name, cat, dur, benefits, steps in data:
            Yoga.objects.create(
                name=name, category=cat, difficulty="beginner", duration_min=dur,
                benefits=benefits, steps=steps,
                image_url=f"https://example.com/images/yoga/{name.lower().replace(' ', '-').replace('(', '').replace(')', '')}.jpg",
            )
        self.stdout.write(f"Created {len(data)} yoga routines.")

    # ---------- DIET PLANS ----------
    def seed_diet_plans(self):
        if DietPlan.objects.exists():
            self.stdout.write('Diet plans already exist, skipping.')
            return
        data = [
            ("Oats with Skimmed Milk", "weight_loss", "breakfast", 250, 12, 40, 4,
             ["Rolled oats", "Skimmed milk", "Honey", "Chopped almonds"]),
            ("Moong Dal Chilla", "weight_loss", "breakfast", 220, 14, 30, 5,
             ["Moong dal", "Onion", "Green chili", "Coriander"]),
            ("Grilled Chicken Salad", "weight_loss", "lunch", 350, 35, 15, 12,
             ["Chicken breast", "Lettuce", "Cucumber", "Olive oil", "Lemon"]),
            ("Vegetable Khichdi", "weight_loss", "dinner", 300, 10, 45, 6,
             ["Rice", "Moong dal", "Mixed vegetables", "Turmeric"]),
            ("Paneer Bhurji", "muscle_gain", "breakfast", 400, 28, 12, 25,
             ["Paneer", "Onion", "Tomato", "Butter"]),
            ("Peanut Butter Banana Smoothie", "weight_gain", "snack", 450, 15, 55, 18,
             ["Banana", "Peanut butter", "Full-fat milk", "Honey"]),
            ("Rajma Chawal", "weight_gain", "lunch", 550, 20, 85, 10,
             ["Kidney beans", "Rice", "Onion-tomato gravy", "Ghee"]),
            ("Chicken Breast with Brown Rice", "muscle_gain", "dinner", 500, 40, 50, 12,
             ["Chicken breast", "Brown rice", "Broccoli", "Olive oil"]),
            ("Egg White Omelette", "muscle_gain", "breakfast", 200, 24, 4, 8,
             ["Egg whites", "Spinach", "Onion", "Black pepper"]),
            ("Sprouts Chaat", "weight_loss", "snack", 150, 9, 22, 3,
             ["Mixed sprouts", "Onion", "Tomato", "Lemon juice"]),
            ("Weight Loss Salad Bowl", "weight_loss", "salad", 180, 8, 20, 6,
             ["Cucumber", "Cherry tomato", "Lettuce", "Feta cheese", "Olive oil"]),
            ("High Protein Salad", "muscle_gain", "salad", 320, 30, 14, 15,
             ["Boiled chicken", "Chickpeas", "Spinach", "Boiled egg", "Olive oil"]),
            ("Fiber Salad", "weight_loss", "salad", 160, 6, 28, 3,
             ["Carrot", "Beetroot", "Cabbage", "Sprouts", "Lemon dressing"]),
        ]
        for name, cat, meal, cal, protein, carbs, fats, ingredients in data:
            DietPlan.objects.create(
                name=name, category=cat, meal_type=meal, calories=cal,
                protein_g=protein, carbs_g=carbs, fats_g=fats,
                ingredients=ingredients,
                instructions=f"Prepare {name.lower()} using the listed ingredients; combine and serve fresh.",
            )
        self.stdout.write(f"Created {len(data)} diet plans.")

    # ---------- USERS ----------
    def seed_users(self):
        if User.objects.exists():
            self.stdout.write('Users already exist, skipping creation, reusing existing.')
            return list(User.objects.all())

        data = [
            ("919999900001", "Raj Patel", 28, "male", 165, 82, "weight_loss", "gu", "free"),
            ("919999900002", "Priya Shah", 34, "female", 160, 68, "weight_loss", "hi", "premium"),
            ("919999900003", "Aman Verma", 22, "male", 175, 60, "weight_gain", "en", "free"),
            ("919999900004", "Neha Joshi", 29, "female", 158, 55, "muscle_gain", "gu", "premium"),
            ("919999900005", "Karan Mehta", 41, "male", 170, 90, "weight_loss", "hi", "free"),
            ("919999900006", "Sneha Desai", 26, "female", 162, 58, "maintenance", "en", "free"),
        ]
        users = []
        for phone, name, age, gender, height, weight, goal, lang, plan in data:
            u = User.objects.create(
                phone=phone, name=name, age=age, gender=gender,
                height_cm=height, weight_kg=weight, goal=goal,
                language=lang, plan=plan, onboarded=True,
            )
            users.append(u)
        self.stdout.write(f"Created {len(users)} users.")
        return users

    # ---------- WATER LOGS, STEPS LOGS, REMINDERS ----------
    def seed_logs_and_reminders(self, users):
        if WaterLog.objects.exists():
            self.stdout.write('Logs already exist, skipping.')
            return

        today = timezone.now()
        for user in users:
            # 7 days of water + steps logs
            for i in range(7):
                day = today - timedelta(days=i)
                WaterLog.objects.create(
                    user=user,
                    amount_ml=random.choice([250, 500, 750, 1000]),
                    logged_at=day,
                )
                StepsLog.objects.create(
                    user=user,
                    steps=random.randint(2000, 12000),
                    calories=round(random.uniform(80, 450), 1),
                    log_date=day.date(),
                )
            # Reminders per user
            reminder_defs = [
                ("workout", "Time for your workout! 💪", time(7, 0)),
                ("water", "Drink a glass of water 💧", time(13, 0)),
                ("walk", "Time for your evening walk 🚶", time(18, 0)),
                ("sleep", "Wind down — good sleep helps recovery 😴", time(22, 0)),
            ]
            for r_type, msg, t in reminder_defs:
                Reminder.objects.create(user=user, type=r_type, message=msg, send_time=t, is_active=True)

        self.stdout.write(f"Created water/steps logs and reminders for {len(users)} users.")

    # ---------- CHAT HISTORY + REPORTS ----------
    def seed_chat_and_reports(self, users):
        if ChatHistory.objects.exists():
            self.stdout.write('Chat history already exists, skipping.')
            return

        sample_convos = [
            ("Suggest a weight loss breakfast", "Try oats with skimmed milk — 250 kcal, high fiber. Want the full recipe?", "diet_request"),
            ("What exercise burns the most calories?", "Burpees! ~200 kcal per session. Want step-by-step instructions?", "exercise_request"),
            ("I did yoga today", "Great job! Consistency is key 🙌 Want tomorrow's routine?", "chat"),
            ("log water 500ml", "Logged 500ml of water 💧 Keep it up!", "log_water"),
            ("log steps 8000", "Logged 8000 steps today 🚶 Nice progress!", "log_steps"),
            ("show my progress", "This week: avg 7200 steps, 2.1L water/day, 4/7 workouts done. Keep going!", "progress_report"),
        ]
        for user in users:
            for msg, reply, intent in random.sample(sample_convos, k=3):
                ChatHistory.objects.create(user=user, message=msg, bot_reply=reply, intent=intent)

            Report.objects.create(
                user=user,
                start_date=date.today() - timedelta(days=7),
                end_date=date.today(),
                summary_json={
                    "avg_steps": random.randint(4000, 10000),
                    "avg_water_l": round(random.uniform(1.5, 3.0), 1),
                    "workouts_done": random.randint(2, 6),
                    "weight_change_kg": round(random.uniform(-2.0, 0.5), 1),
                },
            )
        self.stdout.write(f"Created chat history and weekly reports for {len(users)} users.")
