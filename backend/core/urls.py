from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, ExerciseViewSet, YogaViewSet, DietPlanViewSet,
    WaterLogViewSet, StepsLogViewSet, ReminderViewSet,
    ChatHistoryViewSet, ReportViewSet,
)

router = DefaultRouter()
router.register('users', UserViewSet)
router.register('exercises', ExerciseViewSet)
router.register('yoga', YogaViewSet)
router.register('diet-plans', DietPlanViewSet)
router.register('water-logs', WaterLogViewSet)
router.register('steps-logs', StepsLogViewSet)
router.register('reminders', ReminderViewSet)
router.register('chat-history', ChatHistoryViewSet)
router.register('reports', ReportViewSet)

urlpatterns = router.urls
