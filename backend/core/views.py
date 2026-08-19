from rest_framework import viewsets
from drf_spectacular.utils import extend_schema, extend_schema_view
from .models import (
    User, Exercise, Yoga, DietPlan, WaterLog, StepsLog,
    Reminder, ChatHistory, Report,
)
from .serializers import (
    UserSerializer, ExerciseSerializer, YogaSerializer, DietPlanSerializer,
    WaterLogSerializer, StepsLogSerializer, ReminderSerializer,
    ChatHistorySerializer, ReportSerializer,
)


@extend_schema_view(list=extend_schema(tags=['Users']), create=extend_schema(tags=['Users']))
class UserViewSet(viewsets.ModelViewSet):
    """Manage FitAI Coach users (profile created during WhatsApp onboarding)."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    lookup_field = 'phone'  # GET /api/users/919999999999/


@extend_schema_view(list=extend_schema(tags=['Exercises']))
class ExerciseViewSet(viewsets.ModelViewSet):
    """Exercise content library (100 exercises per the content plan)."""
    queryset = Exercise.objects.all()
    serializer_class = ExerciseSerializer
    filterset_fields = ['category', 'difficulty']


@extend_schema_view(list=extend_schema(tags=['Yoga']))
class YogaViewSet(viewsets.ModelViewSet):
    """Yoga content library (50 poses/routines)."""
    queryset = Yoga.objects.all()
    serializer_class = YogaSerializer
    filterset_fields = ['category']


@extend_schema_view(list=extend_schema(tags=['Diet Plans']))
class DietPlanViewSet(viewsets.ModelViewSet):
    """Diet & salad content library (70 diet plans + 30 salads)."""
    queryset = DietPlan.objects.all()
    serializer_class = DietPlanSerializer
    filterset_fields = ['category', 'meal_type']


@extend_schema_view(list=extend_schema(tags=['Tracking']))
class WaterLogViewSet(viewsets.ModelViewSet):
    """Daily water intake logs per user."""
    queryset = WaterLog.objects.all()
    serializer_class = WaterLogSerializer
    filterset_fields = ['user']


@extend_schema_view(list=extend_schema(tags=['Tracking']))
class StepsLogViewSet(viewsets.ModelViewSet):
    """Daily step count logs per user."""
    queryset = StepsLog.objects.all()
    serializer_class = StepsLogSerializer
    filterset_fields = ['user']


@extend_schema_view(list=extend_schema(tags=['Reminders']))
class ReminderViewSet(viewsets.ModelViewSet):
    """Scheduled WhatsApp reminders (workout / water / walk / sleep / motivation)."""
    queryset = Reminder.objects.all()
    serializer_class = ReminderSerializer
    filterset_fields = ['user', 'type', 'is_active']


@extend_schema_view(list=extend_schema(tags=['Chat History']))
class ChatHistoryViewSet(viewsets.ModelViewSet):
    """Log of every WhatsApp message + bot reply, for debugging and analytics."""
    queryset = ChatHistory.objects.all()
    serializer_class = ChatHistorySerializer
    filterset_fields = ['user', 'intent']


@extend_schema_view(list=extend_schema(tags=['Reports']))
class ReportViewSet(viewsets.ModelViewSet):
    """Weekly progress reports generated for each user."""
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    filterset_fields = ['user']
