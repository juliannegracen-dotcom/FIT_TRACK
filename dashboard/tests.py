from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from workouts.models import WorkoutSession


class DashboardWorkoutStatsTests(TestCase):
    def test_dashboard_uses_logged_sessions_for_daily_stats(self):
        user = get_user_model().objects.create_user(
            username='dashboard-session-user',
            password='test-password',
        )
        WorkoutSession.objects.create(
            user=user,
            title='Morning workout',
            date=timezone.localdate(),
            duration_minutes=45,
            calories_burned=300,
        )
        self.client.login(username='dashboard-session-user', password='test-password')

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'fittrack-theme.css?v=6')
        self.assertEqual(response.context['workouts_completed'], 1)
        self.assertEqual(response.context['workout_minutes'], 45)
        self.assertEqual(response.context['calories_burned'], 300)
