import uuid
from django.db import models


class User(models.Model):
    GOAL_CHOICES = [
        ('weight_loss', 'Weight Loss'),
        ('weight_gain', 'Weight Gain'),
        ('muscle_gain', 'Muscle Gain'),
        ('maintenance', 'Maintenance'),
    ]
    PLAN_CHOICES = [
        ('free', 'Free'),
        ('premium', 'Premium'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    height_cm = models.FloatField(blank=True, null=True)
    weight_kg = models.FloatField(blank=True, null=True)
    goal = models.CharField(max_length=30, choices=GOAL_CHOICES, blank=True, null=True)
    language = models.CharField(max_length=10, default='en')
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES, default='free')
    onboarded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name or self.phone


class Exercise(models.Model):
    CATEGORY_CHOICES = [
        ('weight_loss', 'Weight Loss'),
        ('muscle_gain', 'Muscle Gain'),
        ('home_workout', 'Home Workout'),
        ('senior_citizen', 'Senior Citizen'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    difficulty = models.CharField(max_length=20, blank=True, null=True)
    calories_burn = models.IntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    steps = models.JSONField(default=list, blank=True)
    benefits = models.JSONField(default=list, blank=True)
    image_url = models.URLField(blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.name


class Yoga(models.Model):
    CATEGORY_CHOICES = [
        ('weight_loss', 'Weight Loss Yoga'),
        ('stress_relief', 'Stress Relief'),
        ('back_pain', 'Back Pain'),
        ('flexibility', 'Flexibility'),
        ('meditation', 'Meditation'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    difficulty = models.CharField(max_length=20, blank=True, null=True)
    duration_min = models.IntegerField(blank=True, null=True)
    benefits = models.JSONField(default=list, blank=True)
    steps = models.JSONField(default=list, blank=True)
    image_url = models.URLField(blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.name


class DietPlan(models.Model):
    CATEGORY_CHOICES = [
        ('weight_loss', 'Weight Loss'),
        ('weight_gain', 'Weight Gain'),
        ('muscle_gain', 'Muscle Gain'),
    ]
    MEAL_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
        ('salad', 'Salad'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    meal_type = models.CharField(max_length=20, choices=MEAL_CHOICES, blank=True, null=True)
    calories = models.IntegerField(blank=True, null=True)
    protein_g = models.FloatField(blank=True, null=True)
    carbs_g = models.FloatField(blank=True, null=True)
    fats_g = models.FloatField(blank=True, null=True)
    ingredients = models.JSONField(default=list, blank=True)
    instructions = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class WaterLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='water_logs')
    amount_ml = models.IntegerField()
    logged_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-logged_at']


class StepsLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='steps_logs')
    steps = models.IntegerField()
    calories = models.FloatField(blank=True, null=True)
    log_date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-log_date']


class Reminder(models.Model):
    TYPE_CHOICES = [
        ('workout', 'Workout'),
        ('water', 'Water'),
        ('walk', 'Walk'),
        ('sleep', 'Sleep'),
        ('motivation', 'Motivation'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reminders')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    message = models.TextField(blank=True, null=True)
    send_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.type} @ {self.send_time} ({self.user})"


class ChatHistory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_history')
    message = models.TextField()
    bot_reply = models.TextField(blank=True, null=True)
    intent = models.CharField(max_length=30, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Chat histories'


class Report(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    start_date = models.DateField()
    end_date = models.DateField()
    summary_json = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
