from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from workouts.models import WorkoutPlan, WorkoutSession


class ReportTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='report-page-user',
            password='test-password',
        )
        self.client.login(username='report-page-user', password='test-password')

    def test_csv_report_only_contains_current_users_workouts(self):
        user = get_user_model().objects.create_user(
            username='report-user',
            password='test-password',
        )
        other = get_user_model().objects.create_user(
            username='other-report-user',
            password='test-password',
        )
        plan = WorkoutPlan.objects.create(
            user=user,
            title='My plan',
            scheduled_date=date(2026, 6, 1),
        )
        WorkoutPlan.objects.create(
            user=other,
            title='Private plan',
            scheduled_date=date(2026, 6, 1),
        )
        WorkoutSession.objects.create(
            user=user,
            plan=plan,
            title='My session',
            date=date(2026, 6, 1),
            duration_minutes=45,
        )
        WorkoutSession.objects.create(
            user=other,
            title='Private session',
            date=date(2026, 6, 1),
            duration_minutes=30,
        )
        self.client.login(username='report-user', password='test-password')

        response = self.client.get(
            reverse('report_view'),
            {'start': '2026-06-01', 'end': '2026-06-30', 'format': 'csv'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'My session', response.content)
        self.assertNotIn(b'Private session', response.content)

    def test_report_page_renders_summary(self):
        response = self.client.get(reverse('report_view'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Logged workouts')
        self.assertContains(response, 'class="dashboard-layout"')
        self.assertContains(response, 'id="sidebar"')
