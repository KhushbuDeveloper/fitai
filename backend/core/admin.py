from django.contrib import admin
from .models import (
    User, Exercise, Yoga, DietPlan, WaterLog, StepsLog,
    Reminder, ChatHistory, Report,
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'goal', 'plan', 'onboarded', 'created_at']
    search_fields = ['name', 'phone']
    list_filter = ['goal', 'plan', 'onboarded']


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'difficulty', 'calories_burn']
    list_filter = ['category', 'difficulty']
    search_fields = ['name']


@admin.register(Yoga)
class YogaAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'duration_min']
    list_filter = ['category']
    search_fields = ['name']


@admin.register(DietPlan)
class DietPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'meal_type', 'calories']
    list_filter = ['category', 'meal_type']
    search_fields = ['name']


admin.site.register(WaterLog)
admin.site.register(StepsLog)
admin.site.register(Reminder)
admin.site.register(ChatHistory)
admin.site.register(Report)
