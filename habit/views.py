from django.shortcuts import get_object_or_404
from rest_framework import permissions, viewsets
from rest_framework.generics import (CreateAPIView, DestroyAPIView,
                                     ListAPIView, RetrieveAPIView,
                                     UpdateAPIView)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from habit.models import PleasantHabit, Reminder, UsefulHabit
from habit.paginations import CustomPagination
from habit.serializers import (PleasantHabitSerializer, ReminderSerializer,
                               UsefulHabitSerializer)
from habit.servises import send_telegram_message
from users.permissions import IsOwner


class PleasantHabitCreateApiView(CreateAPIView):
    queryset = PleasantHabit.objects.all()
    serializer_class = PleasantHabitSerializer
    permission_classes = (IsAuthenticated,)

    def perform_create(self, serializer):
        pleasant_habit = serializer.save(owner=self.request.user)


class PleasantHabitListApiView(ListAPIView):
    queryset = PleasantHabit.objects.all()
    serializer_class = PleasantHabitSerializer
    pagination_class = CustomPagination
    permission_classes = (IsAuthenticated, IsOwner)


class PleasantHabitRetrieveApiView(RetrieveAPIView):
    queryset = PleasantHabit.objects.all()
    serializer_class = PleasantHabitSerializer
    permission_classes = (IsAuthenticated, IsOwner)


class PleasantHabitUpdateApiView(UpdateAPIView):
    queryset = PleasantHabit.objects.all()
    serializer_class = PleasantHabitSerializer
    permission_classes = (IsAuthenticated, IsOwner)


class PleasantHabitDestroyApiView(DestroyAPIView):
    queryset = PleasantHabit.objects.all()
    serializer_class = PleasantHabitSerializer
    permission_classes = (IsAuthenticated, IsOwner)


class UsefulHabitCreateApiView(CreateAPIView):
    queryset = UsefulHabit.objects.all()
    serializer_class = UsefulHabitSerializer
    permission_classes = (IsAuthenticated,)

    def perform_create(self, serializer):
        useful_habit = serializer.save()
        useful_habit.owner = self.request.user
        useful_habit.save()


class UsefulHabitListApiView(ListAPIView):
    queryset = UsefulHabit.objects.all()
    serializer_class = UsefulHabitSerializer
    pagination_class = CustomPagination
    permission_classes = (IsAuthenticated, IsOwner)


class UsefulHabitRetrieveApiView(RetrieveAPIView):
    queryset = UsefulHabit.objects.all()
    serializer_class = UsefulHabitSerializer
    permission_classes = (IsAuthenticated, IsOwner)


class UsefulHabitUpdateApiView(UpdateAPIView):
    queryset = UsefulHabit.objects.all()
    serializer_class = UsefulHabitSerializer
    permission_classes = (IsAuthenticated, IsOwner)


class UsefulHabitDestroyApiView(DestroyAPIView):
    queryset = UsefulHabit.objects.all()
    serializer_class = UsefulHabitSerializer
    permission_classes = (IsAuthenticated, IsOwner)


class PublicUsefulHabitViewSet(ListAPIView):
    queryset = UsefulHabit.objects.filter(is_public=True)
    serializer_class = UsefulHabitSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = CustomPagination


class PublicPleasantHabitViewSet(ListAPIView):
    queryset = PleasantHabit.objects.filter(is_public=True)
    serializer_class = PleasantHabitSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = CustomPagination


class ReminderViewSet(viewsets.ModelViewSet):
    serializer_class = ReminderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Reminder.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
