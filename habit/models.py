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
        null=True,
        blank=True,
        related_name="reminder",
    )
    pleasant_habit = models.OneToOneField(
        PleasantHabit,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reminder",
    )
    telegram_chat_id = models.CharField(max_length=64, blank=True)
    last_sent_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "напоминание"
        verbose_name_plural = "напоминания"

    def __str__(self):
        habit = self.useful_habit or self.pleasant_habit
        return f"Напоминание: {habit.action} → @{self.telegram_chat_id}"
