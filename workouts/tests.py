from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from exercise_library.models import Exercise
from .models import WorkoutExercise, WorkoutPlan, WorkoutSession


class WorkoutHistoryTests(TestCase):
    def test_history_url_redirects_to_plans_without_deleting_sessions(self):
        user = get_user_model().objects.create_user(
            username='workout-history-user',
            password='test-password',
        )
        plan = WorkoutPlan.objects.create(user=user, title='Keep this plan')
        WorkoutSession.objects.create(
            user=user,
            plan=plan,
            title='Keep this session',
        )
        self.client.login(
            username='workout-history-user',
            password='test-password',
        )

        response = self.client.get(reverse('workout_history'))

        self.assertRedirects(response, reverse('workout_list'))
        self.assertEqual(WorkoutPlan.objects.filter(user=user).count(), 1)
        self.assertEqual(WorkoutSession.objects.filter(user=user).count(), 1)


class WorkoutPlanAndSessionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='workout-session-user',
            password='test-password',
        )
        self.client.login(username='workout-session-user', password='test-password')

    def test_workout_detail_renders_timers_from_exercise_durations(self):
        plan = WorkoutPlan.objects.create(user=self.user, title='Timed workout')
        WorkoutExercise.objects.create(
            workout=plan,
            exercise_name='Squats',
            duration=0,
            rest_time=45,
        )
        WorkoutExercise.objects.create(
            workout=plan,
            exercise_name='Plank',
            duration=30,
            rest_time=60,
        )

        response = self.client.get(reverse('workout_detail', args=[plan.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-duration="45"')
        self.assertContains(response, 'Rest timer')
        self.assertContains(response, 'data-duration="30"')
        self.assertContains(response, 'Exercise timer')
        self.assertContains(response, 'workout-exercise-timer.js?v=1')

    def test_custom_exercise_cannot_upload_its_demo_video(self):
        plan = WorkoutPlan.objects.create(user=self.user, title='Custom exercise plan')
        upload = SimpleUploadedFile(
            'custom-demo.mp4',
            b'video content',
            content_type='video/mp4',
        )

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse('exercise_custom_create'),
                    {
                        'workout_id': plan.pk,
                        'name': 'Custom lunge',
                        'category': 'Legs',
                        'difficulty': 'Beginner',
                        'equipment': 'None',
                        'description': '',
                        'instructions': '',
                        'image_url': '',
                        'video_file': upload,
                        'default_sets': 3,
                        'default_repetitions': 12,
                        'default_duration': 0,
                        'default_rest_time': 60,
                    },
                )

                self.assertRedirects(
                    response,
                    reverse('exercise_add', args=[plan.pk]),
                )
                exercise = Exercise.objects.get(
                    owner=self.user,
                    name='Custom lunge',
                )
                self.assertFalse(exercise.video_file)


    def test_create_plan_form_renders_and_saves(self):
        response = self.client.get(reverse('workout_create'))
        self.assertRedirects(
            response,
            f"{reverse('workout_list')}?create=1",
        )
        response = self.client.get(reverse('workout_list'), {'create': '1'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'workouts.css?v=workout-builder-5')
        self.assertContains(response, 'workout-builder-dialog')
        self.assertContains(response, 'Your selection')
        exercise = Exercise.objects.create(name='Bench press', category='Chest')

        response = self.client.post(reverse('workout_create'), {
            'title': 'Upper body',
            'description': 'Push and pull training',
            'category': 'Strength',
            'difficulty': 'Beginner',
            'scheduled_date': '2026-06-01',
            'duration': 45,
            'selected_exercises': [exercise.pk],
            f'sets_{exercise.pk}': 4,
            f'repetitions_{exercise.pk}': 10,
        })

        self.assertEqual(response.status_code, 302)
        plan = WorkoutPlan.objects.get(user=self.user, title='Upper body')
        self.assertEqual(
            response['Location'],
            reverse('workout_detail', args=[plan.pk]),
        )
        self.assertTrue(
            WorkoutExercise.objects.filter(
                workout=plan,
                exercise=exercise,
                sets=4,
                repetitions=10,
            ).exists()
        )
        self.assertEqual(
            self.client.get(reverse('workout_list')).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse('workout_detail', args=[plan.pk])).status_code,
            200,
        )

    def test_logging_repeated_sessions_completes_and_reuses_plan(self):
        plan = WorkoutPlan.objects.create(
            user=self.user,
            title='Leg day',
            scheduled_date='2026-06-01',
            duration=40,
        )
        form_response = self.client.get(
            reverse('workout_session_create'),
            {'plan': plan.pk},
        )
        self.assertEqual(form_response.status_code, 200)
        self.assertContains(form_response, 'Leg day')
        self.assertContains(form_response, 'session-timer-display')
        self.assertContains(form_response, 'Workout date')
        self.assertEqual(
            form_response.context['form']['date'].value(),
            timezone.localdate(),
        )

        response = self.client.post(reverse('workout_session_create'), {
            'plan': plan.pk,
            'title': 'Leg day',
            'category': 'Strength',
            'date': '2026-06-01',
            'duration_minutes': 35,
            'calories_burned': 240,
            'notes': 'Felt good',
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response['Location'],
            reverse('workout_detail', args=[plan.pk]),
        )
        self.assertEqual(WorkoutSession.objects.filter(user=self.user).count(), 1)
        plan.refresh_from_db()
        self.assertEqual(plan.status, 'Completed')

        second_session = self.client.post(reverse('workout_session_create'), {
            'plan': plan.pk,
            'title': 'Leg day',
            'category': 'Strength',
            'date': '2026-06-02',
            'duration_minutes': 30,
        })
        self.assertEqual(second_session.status_code, 302)
        self.assertEqual(WorkoutSession.objects.filter(user=self.user).count(), 2)

    def test_user_cannot_log_another_users_plan(self):
        other = get_user_model().objects.create_user(
            username='another-workout-user',
            password='test-password',
        )
        plan = WorkoutPlan.objects.create(user=other, title='Private plan')

        response = self.client.post(reverse('workout_session_create'), {
            'plan': plan.pk,
            'title': 'Private plan',
            'category': 'Strength',
            'date': '2026-06-01',
            'duration_minutes': 30,
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(WorkoutSession.objects.exists())

    def test_completing_plan_routes_through_session_logging(self):
        plan = WorkoutPlan.objects.create(user=self.user, title='Cardio day')

        response = self.client.post(
            reverse('workout_update_status', args=[plan.pk]),
            {'status': 'Completed'},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response['Location'],
            f"{reverse('workout_session_create')}?plan={plan.pk}",
        )
        plan.refresh_from_db()
        self.assertEqual(plan.status, 'Planned')

    def test_exercise_picker_restores_video_demonstrations(self):
        plan = WorkoutPlan.objects.create(user=self.user, title='Push day')
        Exercise.objects.create(name='Push-up', category='Chest')

        response = self.client.get(reverse('exercise_add', args=[plan.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-exercise-video')
        self.assertContains(response, 'data-exercise-name="Push-up"')
        self.assertContains(response, 'id="exercise-video-dialog"')
        self.assertContains(response, 'id="exercise-video-file"')
        self.assertContains(response, 'exercise-selector-video.js')


class AdminVideoUploadTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser(
            username='video-admin',
            email='video-admin@example.com',
            password='test-password',
        )
        self.client.force_login(self.admin)

    def test_admin_can_upload_videos_for_exercises_and_workout_plans(self):
        for route_name in (
            'admin:exercise_library_exercise_add',
            'admin:workouts_workoutplan_add',
        ):
            with self.subTest(route_name=route_name):
                response = self.client.get(reverse(route_name))

                self.assertContains(response, 'name="video_file"')
                self.assertContains(response, 'enctype="multipart/form-data"')
                self.assertContains(response, 'FIT TRACK Admin')
                self.assertNotContains(response, 'Django administration')
