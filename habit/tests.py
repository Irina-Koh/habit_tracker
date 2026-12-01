from datetime import time

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from habit.models import PleasantHabit, UsefulHabit
from users.models import User


class PleasantHabitTestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="arina2009.91@mail.ru", password="testpass"
        )
        self.useful_habit = UsefulHabit.objects.create(
            place="спортзал",
            action="Сто прыжков на скакалке",
            owner=self.user,
            time=time(16, 17, 40),  # 1 минута 40 секунд — TimeField
            is_public=True,
            periodicity=2,
            execution_time=120,
        )
        self.pleasant_habit = PleasantHabit.objects.create(
            place="сауна",
            action="лежать",
            is_public=True,
            periodicity=2,
            time=time(16, 20, 40),
            owner=self.user,
        )

        self.client.force_authenticate(user=self.user)

    def test_pleasant_habit_retrieve(self):
        url = reverse("habit:pleasant_habit_retrieve", args=(self.pleasant_habit.pk,))
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("place"), self.pleasant_habit.place)

    def test_pleasant_habit_create(self):
        url = reverse("habit:pleasant_habit_create")
        data = {
            "place": "сауна",
            "action": "лежать",
            "is_public": True,
            "periodicity": 2,
            "time": "16:20:40",
            "owner": self.user.pk,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PleasantHabit.objects.all().count(), 2)

    def test_pleasant_habit_update(self):
        url = reverse("habit:pleasant_habit_update", args=(self.pleasant_habit.pk,))
        data = {
            "place": "баня",
            "action": "лежать",
            "is_public": True,
            "periodicity": 2,
            "time": "16:20:40",
            "owner": self.user.pk,
        }

        response = self.client.patch(url, data)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("place"), "баня")

    def test_pleasant_habit_delete(self):
        url = reverse("habit:pleasant_habit_delete", args=(self.pleasant_habit.pk,))
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(PleasantHabit.objects.all().count(), 0)

    def test_pleasant_habit_list(self):
        url = reverse("habit:pleasant_habit_list")
        response = self.client.get(url)
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # пагинация
        self.assertEqual(data["count"], 1)
        self.assertIsNone(data["next"])
        self.assertIsNone(data["previous"])

        # ровно один объект в results
        self.assertEqual(len(data["results"]), 1)

        item = data["results"][0]
        expected = {
            "id": self.pleasant_habit.pk,
            "place": self.pleasant_habit.place,
            "action": self.pleasant_habit.action,
            "periodicity": self.pleasant_habit.periodicity,
            "time": "16:20:40",
            "is_public": True,
        }

        for field, value in expected.items():
            self.assertEqual(item[field], value, field)

        # created_at отдаётся, но значение не сравниваем — его ставит auto_now_add
        self.assertIn("created_at", item)
        self.assertIsInstance(item["created_at"], str)
        self.assertTrue(item["created_at"])

    def test_public_pleasant_list_anonymous(self):
        url = reverse("habit:public_pleasant_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class UsefulHabitCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="arina2009.91@mail.ru", password="testpass"
        )
        self.useful_habit = UsefulHabit.objects.create(
            place="спортзал",
            action="сто прыжков на скакалке",
            owner=self.user,
            time=time(16, 20, 40),  # 1 минута 40 секунд — TimeField
            is_public=True,
            periodicity=2,
            reward="попить чай",
            execution_time=120,
        )
        self.pleasant_habit = PleasantHabit.objects.create(
            place="сауна",
            action="лежать",
            is_public=True,
            periodicity=2,
            time=time(16, 20, 40),
            owner=self.user,
        )

        self.client.force_authenticate(user=self.user)

    def test_useful_habit_retrieve(self):
        url = reverse("habit:useful_habit_retrieve", args=(self.useful_habit.pk,))
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("place"), self.useful_habit.place)

    def test_useful_habit_create(self):
        url = reverse("habit:useful_habit_create")
        data = {
            "place": "спортзал",
            "action": "сто прыжков на скакалке",
            "is_public": True,
            "periodicity": 2,
            "reward": "попить чай",
            "execution_time": 120,  # ← добавлено
            # ← добавлено, явно None
            "time": "16:20:40",
            "owner": self.user.pk,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(UsefulHabit.objects.all().count(), 2)

    def test_useful_habit_update(self):
        url = reverse("habit:useful_habit_update", args=(self.useful_habit.pk,))
        data = {
            "place": "дача",
            "action": "сто прыжков на скакалке",
            "is_public": True,
            "periodicity": 2,
            "reward": "попить чай",
            "execution_time": 120,  # ← добавлено# ← добавлено, явно None
            "time": "16:20:40",
            "owner": self.user.pk,
        }

        response = self.client.patch(url, data)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(UsefulHabit.objects.get(pk=self.useful_habit.pk).place, "дача")

    def test_pleasant_habit_delete(self):
        url = reverse("habit:useful_habit_delete", args=(self.useful_habit.pk,))
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(UsefulHabit.objects.all().count(), 0)

    def test_pleasant_habit_list(self):
        url = reverse("habit:useful_habit_list")
        response = self.client.get(url)
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(data["count"], 1)
        self.assertIsNone(data["next"])
        self.assertIsNone(data["previous"])

        self.assertEqual(len(data["results"]), 1)

        item = data["results"][0]
        expected = {
            "id": self.useful_habit.pk,
            "place": self.useful_habit.place,
            "action": self.useful_habit.action,
            "periodicity": self.useful_habit.periodicity,
            "reward": self.useful_habit.reward,
            "execution_time": self.useful_habit.execution_time,  # ← добавлено
            "time": self.useful_habit.time.strftime("%H:%M:%S"),
            "is_public": True,
        }

        for field, value in expected.items():
            self.assertEqual(item[field], value, field)

        self.assertIn("created_at", item)
        self.assertIsInstance(item["created_at"], str)
        self.assertTrue(item["created_at"])

    def test_public_useful_list_anonymous(self):
        """AllowAny: аноним (без force_login) видит список."""
        url = reverse("habit:public_useful_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
