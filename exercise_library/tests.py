from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Exercise, ExerciseFavorite


class ExerciseLibraryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='exercise-user',
            password='test-password',
        )
        self.exercise = Exercise.objects.create(
            name='Test squat',
            category='Legs',
            owner=None,
        )
        self.client.login(username='exercise-user', password='test-password')

    def test_library_lists_public_exercises(self):
        response = self.client.get(reverse('exercise_library'))
        self.assertContains(response, 'Test squat')

    def test_add_exercise_admin_link_is_only_shown_to_admins(self):
        response = self.client.get(reverse('exercise_library'))
        self.assertNotContains(response, 'Add exercise')

        admin_user = get_user_model().objects.create_superuser(
            username='exercise-admin',
            email='exercise-admin@example.com',
            password='test-password',
        )
        self.client.force_login(admin_user)
        response = self.client.get(reverse('exercise_library'))

        self.assertContains(
            response,
            f'href="{reverse("admin:exercise_library_exercise_add")}"',
        )
        self.assertContains(response, 'Add exercise')

    def test_library_shows_demo_button_and_uploaded_video(self):
        self.exercise.video_file = 'exercise_videos/test-squat.mp4'
        self.exercise.save(update_fields=['video_file'])

        response = self.client.get(reverse('exercise_library'))

        self.assertContains(response, 'Video demonstration')
        self.assertContains(response, 'data-video-url="/media/exercise_videos/test-squat.mp4"')
        self.assertContains(response, 'id="exercise-video-file"')
        self.assertContains(response, 'exercise-selector-video.js?v=2')

    def test_favorite_toggle_is_user_scoped(self):
        response = self.client.post(
            reverse('exercise_favorite', args=[self.exercise.pk])
        )
        self.assertRedirects(response, reverse('exercise_library'))
        self.assertTrue(ExerciseFavorite.objects.filter(
            user=self.user,
            exercise=self.exercise,
        ).exists())

