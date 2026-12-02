from django.urls import include, path
from rest_framework.routers import SimpleRouter

from habit.views import (PleasantHabitCreateApiView,
                         PleasantHabitDestroyApiView, PleasantHabitListApiView,
                         PleasantHabitRetrieveApiView,
                         PleasantHabitUpdateApiView,
                         PublicPleasantHabitViewSet, PublicUsefulHabitViewSet,
                         ReminderViewSet, UsefulHabitCreateApiView,
                         UsefulHabitDestroyApiView, UsefulHabitListApiView,
                         UsefulHabitRetrieveApiView, UsefulHabitUpdateApiView)

app_name = "habit"

router = SimpleRouter()

router.register(r"reminders", ReminderViewSet, basename="reminder")
urls = [
    path(
        "pleasant_habit/",
        PleasantHabitListApiView.as_view(),
        name="pleasant_habit_list",
    ),
    path(
        "pleasant_habit/create/",
        PleasantHabitCreateApiView.as_view(),
        name="pleasant_habit_create",
    ),
    path(
        "pleasant_habit/<int:pk>/",
        PleasantHabitRetrieveApiView.as_view(),
        name="pleasant_habit_retrieve",
    ),
    path(
        "pleasant_habit/<int:pk>/update/",
        PleasantHabitUpdateApiView.as_view(),
        name="pleasant_habit_update",
    ),
    path(
        "pleasant_habit/<int:pk>/delete/",
        PleasantHabitDestroyApiView.as_view(),
        name="pleasant_habit_delete",
    ),
    path("useful_habit/", UsefulHabitListApiView.as_view(), name="useful_habit_list"),
    path(
        "useful_habit/create/",
        UsefulHabitCreateApiView.as_view(),
        name="useful_habit_create",
    ),
    path(
        "useful_habit/<int:pk>/",
        UsefulHabitRetrieveApiView.as_view(),
        name="useful_habit_retrieve",
    ),
    path(
        "useful_habit/<int:pk>/update/",
        UsefulHabitUpdateApiView.as_view(),
        name="useful_habit_update",
    ),
    path(
        "useful_habit/<int:pk>/delete/",
        UsefulHabitDestroyApiView.as_view(),
        name="useful_habit_delete",
    ),
    path(
        "public_pleasant_habit/",
        PublicPleasantHabitViewSet.as_view(),
        name="public_pleasant_list",
    ),
    path(
        "public_useful_habit/",
        PublicUsefulHabitViewSet.as_view(),
        name="public_useful_list",
    ),
]

urlpatterns = router.urls + urls
