"""
Adds 40 more real yoga routines (8 each across weight_loss, stress_relief,
back_pain, flexibility, meditation) — combined with the original 10 from
seed_data.py, this reaches the full 50-yoga content target.

Usage:
    python manage.py seed_more_yoga
    python manage.py seed_more_yoga --reset   # clears these 5 categories first
"""
from django.core.management.base import BaseCommand
from core.models import Yoga


class Command(BaseCommand):
    help = "Seed 40 more real yoga routines across all 5 categories"

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Delete existing yoga in these categories first')

    def handle(self, *args, **options):
        if options['reset']:
            deleted, _ = Yoga.objects.filter(
                category__in=['weight_loss', 'stress_relief', 'back_pain', 'flexibility', 'meditation']
            ).delete()
            self.stdout.write(f'Deleted {deleted} existing yoga entries.')
        elif Yoga.objects.filter(name="Chair Pose (Utkatasana)").exists():
            self.stdout.write('Already seeded (found "Chair Pose") — skipping. Use --reset to force re-seed.')
            return

        weight_loss = [
            ("Chair Pose (Utkatasana)", 8, ["Burns thigh and core fat", "Builds heat in the body"],
             ["Stand with feet together", "Bend knees as if sitting in a chair", "Raise arms overhead", "Hold and breathe steadily"]),
            ("Boat Pose (Navasana)", 6, ["Strengthens core intensely", "Boosts metabolism"],
             ["Sit with knees bent", "Lean back slightly, lift feet off floor", "Extend arms forward", "Balance on sit bones"]),
            ("Plank to Chaturanga Flow", 10, ["High calorie burn", "Builds full body strength"],
             ["Start in plank", "Lower halfway with control (chaturanga)", "Push back up to plank", "Repeat in flow"]),
            ("Triangle Pose (Trikonasana)", 8, ["Tones waist and legs", "Improves digestion"],
             ["Step feet wide apart", "Reach one hand down to shin/floor", "Extend other arm up", "Hold and breathe"]),
            ("High Lunge Twist", 7, ["Engages core and legs together", "Aids digestion and fat burn"],
             ["Step into a lunge", "Bring hands to prayer position", "Twist torso toward front leg", "Hold and switch sides"]),
            ("Bridge Pose (Setu Bandhasana)", 8, ["Tones glutes and legs", "Stimulates thyroid for metabolism"],
             ["Lie on back, knees bent", "Press feet down, lift hips", "Clasp hands under back", "Hold and release slowly"]),
            ("Warrior III (Virabhadrasana III)", 6, ["Builds balance and leg strength", "High engagement, high burn"],
             ["Stand tall, hinge forward", "Lift one leg straight back", "Extend arms forward", "Hold, keeping hips level"]),
            ("Sun Salutation Flow (Fast Pace)", 15, ["Full body cardio-yoga combo", "Highest calorie burn among yoga flows"],
             ["Move through the full Surya Namaskar sequence", "Keep pace brisk and continuous", "Sync breath with movement", "Repeat 5-10 rounds"]),
        ]

        stress_relief = [
            ("Standing Forward Fold (Uttanasana)", 5, ["Calms the nervous system", "Releases tension in neck and back"],
             ["Stand tall, hinge at hips", "Fold forward, let head hang", "Bend knees slightly if needed", "Breathe deeply and relax"]),
            ("Reclining Bound Angle (Supta Baddha Konasana)", 10, ["Deeply relaxing", "Opens hips and chest"],
             ["Lie on back", "Bring soles of feet together, knees fall open", "Rest arms at sides, palms up", "Close eyes and breathe slowly"]),
            ("Shoulder Rolls & Neck Release", 5, ["Relieves tension from stress/desk work", "Quick and easy anywhere"],
             ["Sit or stand tall", "Roll shoulders back slowly 10 times", "Gently tilt head side to side", "Breathe deeply throughout"]),
            ("Cat-Cow with Breath Focus", 6, ["Synchronizes breath with movement", "Releases spinal tension"],
             ["Start on hands and knees", "Inhale, arch back (cow)", "Exhale, round spine (cat)", "Move slowly with each breath"]),
            ("Extended Puppy Pose", 6, ["Stretches spine and shoulders", "Calming, grounding posture"],
             ["Start on hands and knees", "Walk hands forward, hips stay up", "Rest forehead on mat", "Hold and breathe deeply"]),
            ("Alternate Nostril Breathing", 8, ["Balances nervous system", "Reduces anxiety quickly"],
             ["Sit comfortably", "Close right nostril, inhale left", "Close left, exhale right", "Continue alternating slowly"]),
            ("Restorative Twist", 7, ["Releases tension in spine", "Very calming"],
             ["Lie on back, knees bent", "Drop knees to one side", "Extend arms out, look opposite direction", "Hold, then switch sides"]),
            ("Corpse Pose (Savasana) with Body Scan", 10, ["Deep full-body relaxation", "Resets the nervous system"],
             ["Lie flat on back, arms at sides", "Close eyes", "Mentally scan and relax each body part", "Stay still and breathe naturally"]),
        ]

        back_pain = [
            ("Sphinx Pose", 6, ["Gently strengthens lower back", "Relieves stiffness"],
             ["Lie on stomach, forearms on floor", "Lift chest, elbows under shoulders", "Keep hips grounded", "Hold and breathe"]),
            ("Knees-to-Chest Pose (Apanasana)", 5, ["Releases lower back tension", "Gentle spinal decompression"],
             ["Lie on back", "Draw both knees to chest", "Hug knees gently", "Rock slightly side to side if comfortable"]),
            ("Locust Pose (Salabhasana)", 6, ["Strengthens muscles supporting the spine", "Improves posture"],
             ["Lie on stomach, arms at sides", "Lift chest and legs slightly", "Keep neck neutral", "Hold briefly, lower with control"]),
            ("Thread the Needle", 7, ["Releases upper back and shoulder tension", "Gentle spinal twist"],
             ["Start on hands and knees", "Slide one arm under the other, shoulder to floor", "Hold and breathe", "Switch sides"]),
            ("Seated Spinal Twist (Ardha Matsyendrasana)", 6, ["Improves spinal mobility", "Relieves mid-back tightness"],
             ["Sit with legs extended", "Cross one foot over opposite knee", "Twist torso toward bent knee", "Hold and switch sides"]),
            ("Pelvic Tilts", 5, ["Strengthens deep core to support spine", "Very gentle, beginner-safe"],
             ["Lie on back, knees bent", "Flatten lower back into floor by tilting pelvis", "Hold briefly", "Release and repeat slowly"]),
            ("Standing Cat-Cow", 6, ["Good alternative if floor work is uncomfortable", "Warms up the spine"],
             ["Stand, hands on thighs", "Arch back, look up (cow)", "Round back, tuck chin (cat)", "Move slowly with breath"]),
            ("Legs Up the Wall (Viparita Karani)", 10, ["Decompresses lower spine", "Reduces swelling and fatigue"],
             ["Sit sideways next to a wall", "Swing legs up the wall", "Lie back, arms relaxed", "Hold for several minutes"]),
        ]

        flexibility = [
            ("Standing Quad Stretch", 5, ["Improves front-thigh flexibility", "Good pre/post workout"],
             ["Stand tall, balance on one leg", "Grab other ankle, pull heel to glute", "Keep knees close together", "Hold and switch sides"]),
            ("Butterfly Pose (Baddha Konasana)", 7, ["Opens hips and inner thighs", "Gentle and accessible"],
             ["Sit with soles of feet together", "Hold feet, sit tall", "Gently press knees toward floor", "Hold and breathe"]),
            ("Standing Side Stretch", 5, ["Lengthens the side body", "Improves lateral flexibility"],
             ["Stand tall, feet hip-width", "Reach one arm overhead, lean to the side", "Hold and feel the stretch", "Switch sides"]),
            ("Lizard Pose", 7, ["Deep hip opener", "Improves hip flexor flexibility"],
             ["Step into a low lunge", "Lower forearms to the floor inside front foot", "Keep back leg extended", "Hold and switch sides"]),
            ("Seated Forward Fold (Paschimottanasana)", 8, ["Stretches hamstrings and spine", "Calms the mind too"],
             ["Sit with legs extended", "Hinge forward from hips", "Reach for feet or shins", "Hold and breathe, don't force it"]),
            ("Cow Face Pose (Gomukhasana) Arms", 5, ["Opens shoulders and triceps", "Improves upper body flexibility"],
             ["Sit or stand tall", "Reach one arm up and bend behind back", "Reach other arm up from below", "Try to clasp hands, or use a strap"]),
            ("Standing Forward Fold with Bent Knees", 5, ["Gentle hamstring and back stretch", "Beginner-friendly"],
             ["Stand tall, feet hip-width", "Bend knees generously, fold forward", "Let head and arms hang", "Hold and breathe"]),
            ("Reclining Hand-to-Big-Toe Pose", 8, ["Deep hamstring stretch", "Improves overall leg flexibility"],
             ["Lie on back", "Loop a strap or hands around one foot", "Extend leg toward ceiling", "Hold and switch sides"]),
        ]

        meditation = [
            ("Body Scan Meditation", 12, ["Reduces overall tension", "Builds body awareness"],
             ["Lie down comfortably", "Bring attention slowly from toes to head", "Notice sensations without judgment", "Breathe naturally throughout"]),
            ("Loving-Kindness Meditation (Metta)", 10, ["Improves emotional wellbeing", "Reduces negative self-talk"],
             ["Sit comfortably, eyes closed", "Silently repeat kind wishes for yourself", "Extend the same wishes to others", "Continue for the full duration"]),
            ("Candle Gazing (Trataka)", 8, ["Improves focus and concentration", "Calms a racing mind"],
             ["Sit facing a candle at eye level", "Gaze softly at the flame", "Blink naturally, don't strain", "Close eyes and visualize the flame if it helps"]),
            ("Walking Meditation", 15, ["Combines mindfulness with gentle movement", "Good for restless minds"],
             ["Walk slowly in a quiet space", "Focus fully on each footstep", "Notice the sensation of walking", "Keep pace slow and deliberate"]),
            ("Breath Counting Meditation", 10, ["Simple entry point for beginners", "Anchors a wandering mind"],
             ["Sit comfortably, eyes closed", "Count each exhale from 1 to 10", "Restart at 1 if you lose count", "Continue for the full duration"]),
            ("Mantra Meditation", 10, ["Provides a mental anchor", "Reduces overthinking"],
             ["Sit comfortably", "Choose a calming word or phrase", "Repeat it silently with each breath", "Let other thoughts pass by gently"]),
            ("Gratitude Meditation", 8, ["Shifts focus to the positive", "Improves overall mood"],
             ["Sit quietly, eyes closed", "Bring to mind 3 things you're grateful for", "Sit with the feeling of gratitude", "Breathe slowly throughout"]),
            ("Progressive Muscle Relaxation", 15, ["Physically releases stored tension", "Great before sleep"],
             ["Lie down comfortably", "Tense each muscle group for 5 seconds, then release", "Move from feet up to head", "Notice the relaxation after each release"]),
        ]

        created = 0
        category_data = [
            ("weight_loss", weight_loss),
            ("stress_relief", stress_relief),
            ("back_pain", back_pain),
            ("flexibility", flexibility),
            ("meditation", meditation),
        ]

        for category, items in category_data:
            for name, duration, benefits, steps in items:
                Yoga.objects.create(
                    name=name, category=category, difficulty="beginner",
                    duration_min=duration, benefits=benefits, steps=steps,
                )
                created += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Added {created} yoga routines.'))
        for category, items in category_data:
            self.stdout.write(f"  {category}: {len(items)}")
        self.stdout.write(f"Total yoga entries in DB now: {Yoga.objects.count()}")