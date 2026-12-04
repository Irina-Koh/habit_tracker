from datetime import datetime
from datetime import time as dt_time
from datetime import timedelta, timezone

import pytz
from django.contrib.auth import get_user_model
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

User = get_user_model()


class PleasantHabit(models.Model):
    """Приятная привычка — способ вознаградить себя за выполнение полезной."""

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="pleasant_habits"
    )
    place = models.CharField(max_length=255, verbose_name="место")
    action = models.CharField(max_length=255, verbose_name="действие")
    time = models.TimeField(verbose_name="время")
    is_public = models.BooleanField(default=False, verbose_name="признак публичности")
    created_at = models.DateTimeField(auto_now_add=True)
    periodicity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name="периодичность (дни)",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "приятная привычка"
        verbose_name_plural = "приятные привычки"

    def __str__(self):
        return f"Приятная: {self.action}"


class UsefulHabit(models.Model):
    """Полезная привычка — само действие, за которое полагается вознаграждение."""

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="useful_habits"
    )
    place = models.CharField(max_length=255, verbose_name="место")
    time = models.TimeField(verbose_name="время")
    action = models.CharField(max_length=255, verbose_name="действие")
    related_pleasant_habit = models.ForeignKey(
        PleasantHabit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="linked_useful_habits",
        verbose_name="связанная приятная привычка",
    )
    periodicity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name="периодичность (дни)",
    )
    reward = models.CharField(max_length=255, blank=True, verbose_name="вознаграждение")
    execution_time = models.PositiveIntegerField(
        validators=[MaxValueValidator(120)],
        verbose_name="время на выполнение (сек)",
    )
    is_public = models.BooleanField(default=False, verbose_name="признак публичности")
    created_at = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def next_occurrence(
        time: datetime.time, periodicity_days: int, *, tz_name="Europe/Moscow"
    ) -> datetime:
        """Следующий момент выполнения привычки в локальном поясе (aware)."""
        tz = pytz.timezone(tz_name)
        now = timezone.now().astimezone(tz)
        today = tz.localize(datetime.combine(now.date(), time))
        if today <= now:
            return today + timedelta(days=periodicity_days)
        return today

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "полезная привычка"
        verbose_name_plural = "полезные привычки"

    def __str__(self):
        return f"Полезная: {self.action}"


class Reminder(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reminders")
    useful_habit = models.OneToOneField(
        UsefulHabit,
        on_delete=models.CASCADE,
        related_name="reminder",
    )

    telegram_chat_id = models.CharField(max_length=64, blank=True)
    last_sent_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    remind_at = models.DateTimeField(verbose_name="когда напомнить")  # UTC, обязательно
    remind_before_minutes = models.PositiveIntegerField(
        default=0,
        verbose_name="напомнить за N минут до времени привычки",
    )

    def next_remind_at(self) -> datetime:
        """Момент отправки в UTC: следующая дата привычки минус сдвиг."""
        local = UsefulHabit.next_occurrence(
            self.useful_habit.time, self.useful_habit.periodicity
        )
        return (local - timedelta(minutes=self.remind_before_minutes)).astimezone(
            timezone.utc
        )

    def save(self, *args, **kwargs):
        if self.remind_at is None:
            self.remind_at = self.next_remind_at()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "напоминание"
        verbose_name_plural = "напоминания"
