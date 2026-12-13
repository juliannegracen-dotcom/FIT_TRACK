from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from workouts.models import WorkoutPlan, WorkoutSession


class ProgressTests(TestCase):
    def test_progress_page_uses_only_logged_in_users_workouts(self):
        user = get_user_model().objects.create_user(
            username='progress-user',
            password='test-password',
        )
        other = get_user_model().objects.create_user(
            username='other-progress-user',
            password='test-password',
        )
        WorkoutPlan.objects.create(
            user=user,
            title='Completed plan without a session',
            scheduled_date=timezone.localdate() - timedelta(days=1),
            status='Completed',
        )
        WorkoutSession.objects.create(user=user, title='My actual session')
        WorkoutSession.objects.create(user=other, title='Other actual session')
        self.client.login(username='progress-user', password='test-password')

        response = self.client.get(reverse('progress_overview'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['completed_count'], 1)
