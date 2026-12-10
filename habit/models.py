from datetime import datetime, timedelta
from datetime import timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

User = get_user_model()


class PleasantHabit(models.Model):
    """Приятная привычка - способ поощрить себя за выполнение полезной."""

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="pleasant_habits"
    )
    place = models.CharField(max_length=255, verbose_name="Место")
    action = models.CharField(max_length=255, verbose_name="Действие")
    time = models.TimeField(verbose_name="Время")
    is_public = models.BooleanField(default=False, verbose_name="Признак публичности")
    created_at = models.DateTimeField(auto_now_add=True)
    periodicity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name="Периодичность (дни)",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Приятная привычка"
        verbose_name_plural = "Приятные привычки"

    def __str__(self):
        return f"Приятная: {self.action}"


class UsefulHabit(models.Model):
    """Полезная привычка - само действие, за которое пользователь вознаграждает."""

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="useful_habits"
    )
    place = models.CharField(max_length=255, verbose_name="Место")
    time = models.TimeField(verbose_name="Время")
    action = models.CharField(max_length=255, verbose_name="Действие")
    related_pleasant_habit = models.ForeignKey(
        PleasantHabit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="linked_useful_habits",
        verbose_name="Связанная приятная привычка",
    )
    periodicity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name="Периодичность (дни)",
    )
    reward = models.CharField(max_length=255, blank=True, verbose_name="Вознаграждение")
    execution_time = models.PositiveIntegerField(
        validators=[MaxValueValidator(120)],
        verbose_name="Время на выполнение (сек)",
    )
    is_public = models.BooleanField(default=False, verbose_name="Признак публичности")
    created_at = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def next_occurrence(habit_time, periodicity_days: int, *, tz_name="Europe/Moscow"):
        """Ближайший момент выполнения привычки в локальной зоне (aware)."""
        tz = ZoneInfo(tz_name)
        now = timezone.now().astimezone(tz)
        today = datetime.combine(now.date(), habit_time, tzinfo=tz)
        if today <= now:
            return today + timedelta(days=periodicity_days)
        return today

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Полезная привычка"
        verbose_name_plural = "Полезные привычки"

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
    remind_at = models.DateTimeField(verbose_name="Когда напомнить")  # UTC, обязательно
    remind_before_minutes = models.PositiveIntegerField(
        default=0,
        verbose_name="Напомнить за N минут до времени привычки",
    )

    def next_remind_at(self) -> datetime:
        """Следующая отправка в UTC: следующий день привычки минус сдвиг."""
        local = UsefulHabit.next_occurrence(
            self.useful_habit.time, self.useful_habit.periodicity
        )
        return (local - timedelta(minutes=self.remind_before_minutes)).astimezone(
            dt_timezone.utc
        )

    def save(self, *args, **kwargs):
        if self.remind_at is None:
            self.remind_at = self.next_remind_at()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Напоминание"
        verbose_name_plural = "Напоминания"
