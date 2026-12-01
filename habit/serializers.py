from rest_framework import serializers

from habit.models import PleasantHabit, UsefulHabit


class PleasantHabitSerializer(serializers.ModelSerializer):

    class Meta:
        model = PleasantHabit
        fields = "__all__"
        read_only_fields = ("is_public", "created_at")


class UsefulHabitSerializer(serializers.ModelSerializer):
    related_pleasant_habit = serializers.PrimaryKeyRelatedField(
        queryset=PleasantHabit.objects.all(),
        required=False,
        allow_null=True,
        default=None,
    )

    class Meta:
        model = UsefulHabit
        fields = "__all__"
        read_only_fields = ("is_public", "created_at")

    def validate(self, data):
        reward = data.get("reward")
        linked = data.get("related_pleasant_habit")

        if reward and linked is not None:
            raise serializers.ValidationError(
                "Заполните только одно: вознаграждение или связанную приятную привычку."
            )
        if not reward and linked is None:
            raise serializers.ValidationError(
                "У полезной привычки должно быть вознаграждение или связанная приятная привычка."
            )
        return data
