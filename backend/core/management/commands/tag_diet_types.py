"""
Tags existing DietPlan rows with the correct diet_type (veg / non_veg / eggetarian).
Safe to run anytime — only updates diet_type, doesn't touch other fields or add rows.

Usage:
    python manage.py tag_diet_types
"""
from django.core.management.base import BaseCommand
from core.models import DietPlan

# Recipes that contain meat/chicken/fish
NON_VEG_KEYWORDS = ["chicken", "fish", "mutton", "prawns", "meat"]
# Recipes that contain eggs but no meat
EGGETARIAN_KEYWORDS = ["egg"]


class Command(BaseCommand):
    help = "Tag existing diet plans with the correct diet_type based on ingredients/name"

    def handle(self, *args, **options):
        updated = {"veg": 0, "non_veg": 0, "eggetarian": 0}

        for plan in DietPlan.objects.all():
            haystack = (plan.name + " " + " ".join(plan.ingredients or [])).lower()

            if any(word in haystack for word in NON_VEG_KEYWORDS):
                new_type = "non_veg"
            elif any(word in haystack for word in EGGETARIAN_KEYWORDS):
                new_type = "eggetarian"
            else:
                new_type = "veg"

            if plan.diet_type != new_type:
                plan.diet_type = new_type
                plan.save()

            updated[new_type] += 1

        self.stdout.write(self.style.SUCCESS('✅ Diet types tagged.'))
        self.stdout.write(f"  Veg: {updated['veg']}")
        self.stdout.write(f"  Non-Veg: {updated['non_veg']}")
        self.stdout.write(f"  Eggetarian: {updated['eggetarian']}")