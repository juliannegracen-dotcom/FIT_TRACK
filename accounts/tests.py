from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class RegistrationTests(TestCase):
    def test_login_and_signup_keep_ambient_background_without_typewriter(self):
        for page_url in (reverse('login'), reverse('register')):
            with self.subTest(page_url=page_url):
                response = self.client.get(page_url)

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'auth-ambient')
                self.assertNotContains(response, 'data-auth-typewriter')
                self.assertNotContains(response, 'typing-line')

    def test_registration_creates_a_regular_user_even_if_admin_flags_are_posted(self):
        response = self.client.post(reverse('register'), {
            'first_name': 'Fit',
            'last_name': 'User',
            'username': 'fitness_user',
            'email': 'fit.user@example.com',
            'password1': 'SafeFitnessPass!839',
            'password2': 'SafeFitnessPass!839',
            'is_staff': 'on',
            'is_superuser': 'on',
        })

        self.assertRedirects(response, reverse('login'))
        user = get_user_model().objects.get(username='fitness_user')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
