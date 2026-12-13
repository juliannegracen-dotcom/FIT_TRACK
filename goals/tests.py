from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Goal


class GoalTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='goal-user',
            password='test-password',
        )
        self.client.login(username='goal-user', password='test-password')

    def test_goal_progress_is_clamped_and_direction_aware(self):
        goal = Goal.objects.create(
            user=self.user,
            title='Run distance',
            baseline_value=0,
            current_value=3,
            target_value=5,
            unit='km',
            direction='increase',
        )
        self.assertEqual(goal.progress_percent, 60)

        goal.direction = 'decrease'
        goal.baseline_value = 90
        goal.current_value = 80
        goal.target_value = 70
        self.assertEqual(goal.progress_percent, 50)

    def test_goal_page_creates_user_owned_goal(self):
        response = self.client.post(reverse('goal_list'), {
            'title': 'Complete ten push-ups',
            'baseline_value': '0',
            'current_value': '2',
            'target_value': '10',
            'unit': 'reps',
            'direction': 'increase',
            'start_date': '2026-01-01',
            'target_date': '2026-12-31',
        })
        self.assertRedirects(response, reverse('goal_list'))
        self.assertTrue(Goal.objects.filter(user=self.user, title='Complete ten push-ups').exists())

    def test_user_cannot_update_another_users_goal(self):
        other = get_user_model().objects.create_user(
            username='other-goal-user',
            password='test-password',
        )
        goal = Goal.objects.create(
            user=other,
            title='Private goal',
            baseline_value=0,
            current_value=1,
            target_value=5,
        )
        response = self.client.post(reverse('goal_update', args=[goal.pk]), {
            'current_value': '4',
            'status': 'Active',
        })
        self.assertEqual(response.status_code, 404)

    def test_goal_list_renders_saved_goal_and_status_controls(self):
        Goal.objects.create(
            user=self.user,
            title='Walk 10 km',
            baseline_value=0,
            current_value=3,
            target_value=10,
        )
        response = self.client.get(reverse('goal_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Walk 10 km')
        self.assertContains(response, 'Completed')
