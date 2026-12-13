from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import BodyMetric


class BodyMetricTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='metric-user',
            password='test-password',
        )
        self.client.login(username='metric-user', password='test-password')

    def test_bmi_is_calculated_when_height_is_recorded(self):
        metric = BodyMetric.objects.create(
            user=self.user,
            weight_kg=72,
            height_cm=180,
        )
        self.assertEqual(metric.bmi, 22.2)

    def test_metric_page_saves_measurement_for_logged_in_user(self):
        response = self.client.post(reverse('body_metric_list'), {
            'date': '2026-06-01',
            'weight_kg': '72.5',
            'height_cm': '180',
            'body_fat_percent': '20',
            'waist_cm': '',
            'hip_cm': '',
            'notes': '',
        })
        self.assertRedirects(response, reverse('body_metric_list'))
        self.assertTrue(BodyMetric.objects.filter(user=self.user, weight_kg=72.5).exists())

    def test_user_cannot_delete_another_users_measurement(self):
        other = get_user_model().objects.create_user(
            username='other-metric-user',
            password='test-password',
        )
        metric = BodyMetric.objects.create(user=other, weight_kg=60)
        response = self.client.post(reverse('body_metric_delete', args=[metric.pk]))
        self.assertEqual(response.status_code, 404)

    def test_metric_page_renders_history(self):
        BodyMetric.objects.create(user=self.user, weight_kg=72.5)
        response = self.client.get(reverse('body_metric_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Recent measurements')
        self.assertContains(response, '72.50 kg')
