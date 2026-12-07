"""
Adds 15 exercises, 15 yoga poses and 15 diet plans to the database.

Safe to run more than once: each item is matched by its name, so an item
that already exists is left as it is (admin edits are kept) and nothing is
duplicated. It only touches the Exercise, Yoga and DietPlan tables.

Usage:
    python manage.py seed_live_content
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import Exercise, Yoga, DietPlan


# (name, category, difficulty, calories_burn per ~15 min, description, steps, benefits)
EXERCISES = [
    ("Brisk Walking", "weight_loss", "beginner", 70,
     "A steady, fast-paced walk that raises the heart rate without running.",
     ["Stand tall with shoulders relaxed", "Walk at a pace where talking is a little harder than usual",
      "Swing arms naturally", "Keep going for 15-30 minutes"],
     ["Easy cardio for all levels", "Builds daily step count"]),
    ("Skater Jumps", "weight_loss", "intermediate", 130,
     "Side-to-side jumps that mimic a speed skater's stride.",
     ["Stand on your right leg", "Jump sideways to land softly on your left leg",
      "Swing the right leg behind you", "Jump back to the right and repeat"],
     ["Cardio", "Leg strength and balance"]),
    ("Inchworm Walkouts", "weight_loss", "intermediate", 100,
     "Walk your hands out to a plank and back to standing.",
     ["Stand with feet hip-width apart", "Bend forward and place hands on the floor",
      "Walk hands forward into a plank", "Walk hands back and stand up"],
     ["Full body warm-up", "Hamstring and shoulder mobility"]),
    ("Shadow Boxing", "weight_loss", "beginner", 110,
     "Throwing light punches in the air while staying light on your feet.",
     ["Stand in a staggered stance, hands up by your chin", "Throw alternating straight punches",
      "Add hooks once comfortable", "Keep moving your feet for the full round"],
     ["Cardio", "Coordination"]),
    ("Goblet Squat", "muscle_gain", "intermediate", 120,
     "A squat holding one dumbbell or kettlebell at chest height.",
     ["Hold a dumbbell vertically at your chest", "Stand with feet shoulder-width apart",
      "Sit hips down and back, keeping chest up", "Drive through heels to stand"],
     ["Leg and glute strength", "Teaches good squat form"]),
    ("Romanian Deadlift", "muscle_gain", "intermediate", 130,
     "A hip hinge with dumbbells or a barbell that targets the back of the legs.",
     ["Hold weights in front of thighs", "Soften knees slightly",
      "Push hips back and lower the weights along your legs", "Squeeze glutes to return to standing"],
     ["Hamstring and glute strength", "Builds a strong hip hinge"]),
    ("Lat Pulldown", "muscle_gain", "beginner", 90,
     "A cable machine pull that works the upper back.",
     ["Sit at the machine, thighs under the pad", "Grip the bar slightly wider than shoulders",
      "Pull the bar to your upper chest", "Return slowly with control"],
     ["Upper back strength", "Prepares for pull-ups"]),
    ("Dumbbell Shoulder Press", "muscle_gain", "intermediate", 100,
     "Pressing dumbbells overhead from shoulder height, seated or standing.",
     ["Hold dumbbells at shoulder height, palms forward", "Brace your core",
      "Press the weights overhead", "Lower slowly back to shoulders"],
     ["Shoulder strength", "Upper body muscle"]),
    ("Reverse Lunges", "home_workout", "beginner", 110,
     "Stepping backwards into a lunge, which is often easier to balance than a forward lunge.",
     ["Stand tall, feet together", "Step one foot back and lower both knees",
      "Push through the front heel to stand", "Alternate legs"],
     ["Leg strength", "Balance"]),
    ("Bird Dog", "home_workout", "beginner", 50,
     "A slow, controlled core exercise done on hands and knees.",
     ["Start on hands and knees", "Extend right arm forward and left leg back",
      "Hold for 2 seconds, keeping hips level", "Return and switch sides"],
     ["Core stability", "Posture"]),
    ("Dead Bug", "home_workout", "beginner", 50,
     "A lying core exercise with alternating arm and leg movements.",
     ["Lie on your back, arms up, knees bent at 90 degrees", "Press lower back into the floor",
      "Lower opposite arm and leg toward the floor", "Return and switch sides"],
     ["Core strength", "Coordination"]),
    ("Calf Raises", "home_workout", "beginner", 40,
     "Rising onto the toes to work the calf muscles. Hold a wall for balance if needed.",
     ["Stand with feet hip-width apart", "Rise up onto your toes",
      "Pause for a second at the top", "Lower your heels slowly"],
     ["Calf strength", "Ankle stability"]),
    ("Seated Marching", "senior_citizen", "beginner", 30,
     "Lifting the knees one at a time while sitting in a sturdy chair.",
     ["Sit tall near the front of a chair", "Hold the sides of the seat",
      "Lift one knee, then lower it", "Alternate legs at a comfortable pace"],
     ["Gentle movement while seated", "Hip and leg mobility"]),
    ("Heel-to-Toe Walk", "senior_citizen", "beginner", 25,
     "Walking in a straight line, placing the heel of one foot just in front of the toes of the other.",
     ["Stand next to a wall or counter for support", "Place one heel directly in front of the other foot's toes",
      "Take 10-20 slow steps", "Look ahead, not at your feet"],
     ["Balance practice", "Walking confidence"]),
    ("Seated Leg Extensions", "senior_citizen", "beginner", 25,
     "Straightening one leg at a time while seated.",
     ["Sit tall in a sturdy chair", "Slowly straighten one knee until the leg is level",
      "Hold for 2 seconds", "Lower slowly and switch legs"],
     ["Thigh strength", "Makes standing up easier"]),
]

# (name, category, difficulty, duration_min, benefits, steps)
YOGA = [
    ("Mountain Pose (Tadasana)", "flexibility", "beginner", 3,
     ["Improves posture awareness", "Grounding starting pose"],
     ["Stand with feet together or hip-width apart", "Spread weight evenly through both feet",
      "Lengthen the spine, relax the shoulders", "Breathe slowly for 5-10 breaths"]),
    ("Tree Pose (Vrikshasana)", "flexibility", "beginner", 5,
     ["Balance", "Focus"],
     ["Stand in Mountain Pose", "Place one foot on the inner calf or thigh, not the knee",
      "Bring palms together at the chest", "Hold for 5 breaths, then switch sides"]),
    ("Wide-Legged Forward Fold (Prasarita Padottanasana)", "flexibility", "intermediate", 5,
     ["Stretches hamstrings and inner legs", "Calming"],
     ["Step feet wide apart, toes slightly in", "Hands on hips, lengthen the spine",
      "Hinge forward and place hands on the floor or blocks", "Hold for 5-8 breaths and rise slowly"]),
    ("Low Lunge (Anjaneyasana)", "flexibility", "beginner", 5,
     ["Opens the hip flexors", "Stretches the front of the thighs"],
     ["From a lunge, lower the back knee to a mat", "Keep the front knee over the ankle",
      "Raise arms overhead", "Hold for 5 breaths, then switch sides"]),
    ("Chair Pose (Utkatasana)", "weight_loss", "intermediate", 5,
     ["Leg strength", "Builds heat in the body"],
     ["Stand with feet together", "Bend knees as if sitting back into a chair",
      "Raise arms alongside the ears", "Hold for 5 breaths and stand up"]),
    ("Warrior I (Virabhadrasana I)", "weight_loss", "beginner", 5,
     ["Leg strength", "Stamina"],
     ["Step one foot back, back foot angled out", "Bend the front knee over the ankle",
      "Square hips forward and raise arms", "Hold for 5 breaths, then switch sides"]),
    ("Bow Pose (Dhanurasana)", "weight_loss", "intermediate", 5,
     ["Strengthens the back", "Opens the chest and shoulders"],
     ["Lie on your stomach", "Bend knees and hold your ankles",
      "Lift chest and thighs off the floor", "Hold for 3-5 breaths and release slowly"]),
    ("Garland Pose (Malasana)", "weight_loss", "beginner", 4,
     ["Opens the hips", "Ankle mobility"],
     ["Stand with feet wider than hips, toes out", "Lower into a deep squat",
      "Bring palms together, elbows inside the knees", "Hold for 5 breaths"]),
    ("Sphinx Pose (Salamba Bhujangasana)", "back_pain", "beginner", 4,
     ["Gentle back extension", "Opens the chest"],
     ["Lie on your stomach", "Place elbows under shoulders, forearms on the floor",
      "Lift the chest gently, keeping hips down", "Hold for 5-8 breaths"]),
    ("Happy Baby Pose (Ananda Balasana)", "back_pain", "beginner", 4,
     ["Releases the lower back", "Opens the hips"],
     ["Lie on your back", "Bring knees toward the armpits",
      "Hold the outer edges of the feet", "Rock gently side to side for 5-8 breaths"]),
    ("Supine Spinal Twist (Supta Matsyendrasana)", "back_pain", "beginner", 5,
     ["Gentle spine rotation", "Relaxing"],
     ["Lie on your back, arms out to the sides", "Bring both knees to the chest",
      "Lower knees to one side, look the other way", "Hold for 5-8 breaths, then switch sides"]),
    ("Easy Pose with Breath Awareness (Sukhasana)", "stress_relief", "beginner", 5,
     ["Calms the mind", "Encourages slow breathing"],
     ["Sit cross-legged on a cushion", "Rest hands on the knees",
      "Close the eyes and notice each breath", "Continue for 5 minutes"]),
    ("Bee Breath (Bhramari Pranayama)", "stress_relief", "beginner", 5,
     ["Relaxing", "Helps quiet a busy mind"],
     ["Sit comfortably with eyes closed", "Inhale deeply through the nose",
      "Exhale while making a soft humming sound", "Repeat 5-10 rounds"]),
    ("Yoga Nidra (Guided Rest)", "meditation", "beginner", 20,
     ["Deep relaxation", "Rest without sleeping"],
     ["Lie on your back with a blanket", "Follow a guided recording or count slow breaths",
      "Move attention through each body part", "Rest quietly, then roll to one side to get up"]),
    ("Box Breathing Meditation", "meditation", "beginner", 8,
     ["Steadies the breath", "Improves focus"],
     ["Sit upright and relax the shoulders", "Inhale for a count of 4, hold for 4",
      "Exhale for 4, hold for 4", "Repeat for the full duration"]),
]

# (name, category, meal_type, diet_type, calories, protein_g, carbs_g, fats_g, ingredients, instructions)
# Nutrition values are approximate, per serving.
DIET_PLANS = [
    ("Vegetable Oats Upma", "weight_loss", "breakfast", "veg", 280, 9, 42, 8,
     ["Rolled oats 1/2 cup", "Onion", "Carrot", "Green peas", "Mustard seeds", "Curry leaves", "Oil 1 tsp"],
     "Dry roast the oats. Temper mustard seeds and curry leaves in oil, sauté the vegetables, add water and salt, then stir in the oats and cook until soft."),
    ("Poha with Peanuts", "weight_loss", "breakfast", "vegan", 300, 7, 48, 9,
     ["Thick poha 1 cup", "Onion", "Peanuts 1 tbsp", "Turmeric", "Lemon", "Coriander", "Oil 1 tsp"],
     "Rinse and drain the poha. Roast peanuts, sauté onion with turmeric, add poha and salt, mix well and finish with lemon and coriander."),
    ("Roasted Makhana", "weight_loss", "snack", "veg", 150, 5, 22, 5,
     ["Makhana (fox nuts) 1 cup", "Ghee 1 tsp", "Black pepper", "Salt"],
     "Roast makhana in ghee on low heat until crisp, then season with pepper and salt."),
    ("Chickpea Cucumber Salad", "weight_loss", "salad", "vegan", 240, 11, 32, 7,
     ["Boiled chickpeas 1/2 cup", "Cucumber", "Tomato", "Onion", "Lemon juice", "Olive oil 1 tsp", "Mint"],
     "Chop the vegetables, toss with chickpeas, lemon juice, olive oil, salt and mint."),
    ("Grilled Fish with Sautéed Vegetables", "weight_loss", "dinner", "non_veg", 350, 34, 14, 16,
     ["Fish fillet 150 g", "Lemon", "Garlic", "Zucchini", "Bell pepper", "Beans", "Oil 2 tsp"],
     "Marinate fish with lemon, garlic and salt, then grill. Sauté the vegetables lightly and serve together."),
    ("Dal Tadka with Jowar Roti", "weight_loss", "lunch", "veg", 380, 17, 58, 9,
     ["Toor dal 1/2 cup", "Jowar roti 2", "Tomato", "Garlic", "Cumin", "Ghee 1 tsp"],
     "Pressure cook the dal, add a tadka of ghee, cumin, garlic and tomato, and serve with fresh jowar rotis."),
    ("Paneer Paratha with Curd", "weight_gain", "breakfast", "veg", 550, 22, 55, 26,
     ["Whole wheat flour 1 cup", "Paneer 80 g", "Green chilli", "Coriander", "Ghee 2 tsp", "Curd 1/2 cup"],
     "Stuff dough with spiced grated paneer, roll and cook on a tawa with ghee. Serve with curd."),
    ("Banana Oats Milkshake", "weight_gain", "snack", "veg", 480, 16, 70, 15,
     ["Banana 2", "Oats 1/4 cup", "Full-fat milk 300 ml", "Dates 2", "Almonds 6"],
     "Blend all ingredients until smooth and serve chilled."),
    ("Chicken Curry with Rice", "weight_gain", "lunch", "non_veg", 650, 38, 72, 22,
     ["Chicken 150 g", "Cooked rice 1.5 cups", "Onion", "Tomato", "Ginger-garlic paste", "Spices", "Oil 1 tbsp"],
     "Cook onion, tomato and ginger-garlic with spices, add chicken and simmer until done. Serve with rice."),
    ("Rajma Rice Bowl with Ghee", "weight_gain", "dinner", "veg", 600, 20, 92, 16,
     ["Cooked rajma 1 cup", "Cooked rice 1.5 cups", "Onion", "Tomato", "Ghee 2 tsp"],
     "Simmer cooked rajma in an onion-tomato gravy and serve over rice with a spoon of ghee."),
    ("Egg Bhurji with Multigrain Toast", "muscle_gain", "breakfast", "eggetarian", 420, 26, 32, 20,
     ["Eggs 3", "Multigrain bread 2 slices", "Onion", "Tomato", "Green chilli", "Oil 1 tsp"],
     "Scramble the eggs with sautéed onion, tomato and chilli. Serve with toasted bread."),
    ("Soya Chunks Pulao", "muscle_gain", "lunch", "vegan", 480, 28, 66, 10,
     ["Soya chunks 1/2 cup", "Basmati rice 1/2 cup", "Mixed vegetables", "Whole spices", "Oil 2 tsp"],
     "Soak and squeeze the soya chunks. Sauté with whole spices and vegetables, add rice and water, and cook until done."),
    ("Paneer Tikka with Mint Chutney", "muscle_gain", "dinner", "veg", 400, 28, 14, 26,
     ["Paneer 150 g", "Hung curd", "Bell pepper", "Onion", "Tikka spices", "Mint chutney"],
     "Marinate paneer and vegetables in spiced hung curd, grill or bake until charred, and serve with mint chutney."),
    ("Tofu Vegetable Stir Fry", "muscle_gain", "dinner", "vegan", 380, 24, 30, 18,
     ["Firm tofu 150 g", "Broccoli", "Bell pepper", "Carrot", "Soy sauce", "Garlic", "Oil 2 tsp"],
     "Pan-fry tofu cubes until golden, add garlic and vegetables, stir fry on high heat and finish with soy sauce."),
    ("Curd Bowl with Nuts and Seeds", "muscle_gain", "snack", "veg", 320, 18, 20, 18,
     ["Thick curd 1 cup", "Almonds 6", "Walnuts 2", "Pumpkin seeds 1 tbsp", "Honey 1 tsp"],
     "Top thick curd with chopped nuts, seeds and a drizzle of honey."),
]


class Command(BaseCommand):
    help = "Add 15 exercises, 15 yoga poses and 15 diet plans (skips items that already exist by name)"

    @transaction.atomic
    def handle(self, *args, **options):
        added = {"Exercises": 0, "Yoga": 0, "Diet plans": 0}

        for name, category, difficulty, cal, desc, steps, benefits in EXERCISES:
            _, created = Exercise.objects.get_or_create(name=name, defaults=dict(
                category=category, difficulty=difficulty, calories_burn=cal,
                description=desc, steps=steps, benefits=benefits,
            ))
            added["Exercises"] += created

        for name, category, difficulty, duration, benefits, steps in YOGA:
            _, created = Yoga.objects.get_or_create(name=name, defaults=dict(
                category=category, difficulty=difficulty, duration_min=duration,
                benefits=benefits, steps=steps,
            ))
            added["Yoga"] += created

        for (name, category, meal, diet_type, cal, p, c, f, ingredients, instructions) in DIET_PLANS:
            _, created = DietPlan.objects.get_or_create(name=name, defaults=dict(
                category=category, meal_type=meal, diet_type=diet_type, calories=cal,
                protein_g=p, carbs_g=c, fats_g=f, ingredients=ingredients, instructions=instructions,
            ))
            added["Diet plans"] += created

        for label, n in added.items():
            self.stdout.write(f"{label}: {n} added")
        self.stdout.write(self.style.SUCCESS(
            f"Totals now: {Exercise.objects.count()} exercises, "
            f"{Yoga.objects.count()} yoga, {DietPlan.objects.count()} diet plans"
        ))
