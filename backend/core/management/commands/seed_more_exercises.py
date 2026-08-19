"""
Adds 30 more real exercises: 10 Weight Loss, 10 Muscle Gain, 10 Home Workout.

Note: the Exercise model's categories are weight_loss / muscle_gain / home_workout /
senior_citizen — there's no literal "weight_gain" category. In practice, muscle_gain
exercises ARE the weight-gain exercises (strength training + surplus calories = weight
gain), so that category covers both goals. home_workout is added as a general
equipment-free bucket that works for any goal.

This command ADDS to existing data — it does not delete anything, so it's safe to run
even after your original seed_data.py. Running it twice will create duplicates, so only
run it once (or add --reset to wipe just these categories first).

Usage:
    python manage.py seed_more_exercises
    python manage.py seed_more_exercises --reset   # clears weight_loss/muscle_gain/home_workout first
"""
from django.core.management.base import BaseCommand
from core.models import Exercise


class Command(BaseCommand):
    help = "Seed 30 more real exercises (10 weight loss, 10 muscle gain, 10 home workout)"

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Delete existing exercises in these 3 categories first')

    def handle(self, *args, **options):
        if options['reset']:
            deleted, _ = Exercise.objects.filter(
                category__in=['weight_loss', 'muscle_gain', 'home_workout']
            ).delete()
            self.stdout.write(f'Deleted {deleted} existing exercises in these categories.')
        elif Exercise.objects.filter(name="Jump Rope").exists():
            self.stdout.write('Already seeded (found "Jump Rope") — skipping. Use --reset to force re-seed.')
            return

        weight_loss = [
            ("Brisk Walking", "beginner", 150,
             ["Walk at a pace where talking is possible but slightly breathless", "Keep a steady 30-45 min pace", "Swing arms naturally", "Maintain upright posture"],
             ["Burns fat without joint stress", "Improves cardiovascular health", "Easy to sustain daily"]),
            ("Jump Rope", "intermediate", 220,
             ["Hold rope handles at hip height", "Jump just high enough to clear the rope", "Land softly on balls of feet", "Keep a steady rhythm"],
             ["Very high calorie burn per minute", "Improves coordination", "No equipment beyond a rope"]),
            ("Cycling (Stationary)", "beginner", 260,
             ["Adjust seat to hip height", "Pedal at moderate resistance", "Maintain steady cadence 20-30 min", "Keep back straight"],
             ["Low impact on joints", "Strong cardio + leg toning", "Easy to track progress"]),
            ("High Knees", "beginner", 130,
             ["Stand tall, drive one knee up to hip height", "Switch legs quickly", "Pump arms in rhythm", "Keep core engaged"],
             ["Fast calorie burn", "Improves agility", "No equipment needed"]),
            ("Rowing Machine", "intermediate", 250,
             ["Push off with legs first", "Lean back slightly, pull handle to chest", "Extend arms, then bend knees to return", "Repeat in smooth rhythm"],
             ["Full body cardio", "Builds back and leg strength", "Low impact"]),
            ("Stair Climbing", "intermediate", 200,
             ["Step up one stair at a time", "Push through heel of front foot", "Keep pace steady", "Use railing only for balance if needed"],
             ["Strong lower body + cardio combo", "No gym required", "Builds glute strength"]),
            ("Kickboxing Basics", "intermediate", 240,
             ["Stand in fighting stance", "Throw controlled punches and kicks", "Keep core tight throughout", "Return to stance after each strike"],
             ["High calorie burn", "Improves coordination and stress relief", "Full body engagement"]),
            ("Zumba / Dance Cardio", "beginner", 210,
             ["Follow basic step patterns", "Keep moving continuously for the song", "Engage core and arms", "Focus on rhythm, not perfection"],
             ["Fun, sustainable cardio", "Improves mood", "Works full body"]),
            ("Swimming (Freestyle)", "intermediate", 300,
             ["Kick from the hips, not knees", "Rotate body with each stroke", "Breathe every 2-3 strokes", "Keep a steady pace for laps"],
             ["Zero joint impact", "Works entire body", "Excellent calorie burn"]),
            ("Elliptical Trainer", "beginner", 230,
             ["Stand upright, hold handles lightly", "Push and pull in smooth motion", "Maintain steady pace 20-30 min", "Engage core throughout"],
             ["Low impact cardio", "Works arms and legs together", "Easy on knees"]),
        ]

        muscle_gain = [
            ("Barbell Squats", "intermediate", 220,
             ["Bar rests on upper back", "Feet shoulder-width apart", "Lower until thighs parallel to floor", "Drive up through heels"],
             ["Builds leg and glute mass", "Boosts overall strength", "Triggers growth hormone release"]),
            ("Barbell Deadlift", "advanced", 240,
             ["Feet hip-width, bar over midfoot", "Hinge at hips, grip bar", "Drive through heels, stand tall", "Lower with control"],
             ["Builds total body mass", "Strengthens posterior chain", "One of the best mass-builders"]),
            ("Bench Press", "intermediate", 200,
             ["Lie on bench, grip bar slightly wider than shoulders", "Lower bar to mid-chest", "Press up until arms extend", "Keep feet planted"],
             ["Builds chest, shoulders, triceps", "Core strength lift for upper body mass"]),
            ("Pull-ups", "advanced", 180,
             ["Grip bar shoulder-width, palms facing away", "Pull chin above bar", "Lower with control", "Keep core engaged throughout"],
             ["Builds back width and arm strength", "Bodyweight mass builder"]),
            ("Overhead Shoulder Press", "intermediate", 160,
             ["Hold dumbbells/barbell at shoulder height", "Press straight overhead", "Lower with control", "Keep core tight to protect lower back"],
             ["Builds shoulder mass", "Improves upper body pressing strength"]),
            ("Barbell Rows", "intermediate", 190,
             ["Hinge at hips, back flat", "Pull bar to lower ribs", "Squeeze shoulder blades together", "Lower with control"],
             ["Builds back thickness", "Improves posture and pulling strength"]),
            ("Dumbbell Lunges", "beginner", 150,
             ["Hold dumbbells at sides", "Step forward, lower until both knees at 90°", "Push back to start", "Alternate legs"],
             ["Builds leg and glute size", "Improves balance and unilateral strength"]),
            ("Dips", "intermediate", 170,
             ["Support body on parallel bars", "Lower until upper arms parallel to floor", "Push back up to start", "Keep torso slightly forward"],
             ["Builds chest and triceps mass", "Bodyweight compound movement"]),
            ("Barbell Bicep Curls", "beginner", 100,
             ["Hold bar shoulder-width, palms forward", "Curl to shoulder height", "Lower slowly with control", "Keep elbows fixed at sides"],
             ["Isolated arm mass builder", "Improves grip and arm strength"]),
            ("Weighted Plank", "intermediate", 90,
             ["Forearms and toes on floor, plate on back", "Keep body in straight line", "Brace core hard", "Hold for time"],
             ["Builds core stability needed for heavy lifts", "Supports overall strength gains"]),
        ]

        home_workout = [
            ("Bodyweight Squats", "beginner", 120,
             ["Feet shoulder-width apart", "Lower hips back and down", "Keep chest up, knees behind toes", "Push back up to standing"],
             ["No equipment needed", "Builds functional leg strength"]),
            ("Push-up Variations", "beginner", 110,
             ["Standard, incline, or knee push-ups based on level", "Lower chest toward floor", "Push back up fully", "Keep core braced"],
             ["Scales to any fitness level", "Builds chest, shoulders, triceps"]),
            ("Glute Bridges", "beginner", 90,
             ["Lie on back, knees bent, feet flat", "Push hips up, squeeze glutes", "Hold briefly at top", "Lower with control"],
             ["Strengthens glutes and lower back", "Great for beginners"]),
            ("Bicycle Crunches", "beginner", 100,
             ["Lie on back, hands behind head", "Bring opposite elbow to opposite knee", "Alternate sides in pedaling motion", "Keep lower back pressed to floor"],
             ["Targets obliques and core", "No equipment needed"]),
            ("Superman Hold", "beginner", 70,
             ["Lie face down, arms extended forward", "Lift arms, chest, and legs off floor together", "Hold briefly", "Lower with control"],
             ["Strengthens lower back", "Improves posture"]),
            ("Tricep Dips (Chair)", "beginner", 100,
             ["Hands on edge of sturdy chair, legs extended", "Lower body by bending elbows", "Push back up", "Keep elbows pointing back"],
             ["Builds tricep strength at home", "No weights needed"]),
            ("Side Plank", "intermediate", 80,
             ["Lie on side, prop up on forearm", "Lift hips so body forms a straight line", "Hold position", "Switch sides"],
             ["Strengthens obliques", "Improves core stability"]),
            ("Step-ups (Stair or Chair)", "beginner", 130,
             ["Step one foot fully onto a stable stair/chair", "Push through heel to stand up", "Step back down with control", "Alternate legs"],
             ["Builds leg strength", "Uses furniture, no gym needed"]),
            ("Wall Sit", "beginner", 90,
             ["Back against wall, slide down to chair position", "Thighs parallel to floor", "Hold position", "Keep core engaged"],
             ["Builds leg endurance", "Zero equipment"]),
            ("Standing Oblique Crunch", "beginner", 85,
             ["Stand tall, hands behind head", "Bring elbow toward opposite raised knee", "Return to standing", "Alternate sides"],
             ["Works core standing (easy on lower back)", "Good for all fitness levels"]),
        ]

        created = 0
        for name, diff, cal, steps, benefits in weight_loss:
            Exercise.objects.create(
                name=name, category="weight_loss", difficulty=diff, calories_burn=cal,
                description=f"{name} — an effective {diff}-level cardio exercise for weight loss.",
                steps=steps, benefits=benefits,
            )
            created += 1

        for name, diff, cal, steps, benefits in muscle_gain:
            Exercise.objects.create(
                name=name, category="muscle_gain", difficulty=diff, calories_burn=cal,
                description=f"{name} — a {diff}-level strength exercise for building muscle and healthy weight gain.",
                steps=steps, benefits=benefits,
            )
            created += 1

        for name, diff, cal, steps, benefits in home_workout:
            Exercise.objects.create(
                name=name, category="home_workout", difficulty=diff, calories_burn=cal,
                description=f"{name} — a {diff}-level exercise needing no equipment.",
                steps=steps, benefits=benefits,
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Added {created} exercises.'))
        self.stdout.write(f"  Weight Loss: {len(weight_loss)}")
        self.stdout.write(f"  Muscle Gain (covers weight-gain goal too): {len(muscle_gain)}")
        self.stdout.write(f"  Home Workout: {len(home_workout)}")
        self.stdout.write(f"Total exercises in DB now: {Exercise.objects.count()}")