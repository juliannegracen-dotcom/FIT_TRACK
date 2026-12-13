
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import WorkoutPlan, WorkoutExercise
from .forms import (
    WorkoutPlanForm,
    WorkoutExerciseForm,
    ExerciseForm,
    WorkoutSessionForm,
)

from exercise_library.models import Exercise, ExerciseFavorite
from .models import WorkoutSession


# ==========================================
# WORKOUT PLANNING
# ==========================================

def _workout_plan_list_context(request, plan_form=None, selected_exercise_ids=None):
    plans = WorkoutPlan.objects.filter(
        user=request.user
    )

    search = request.GET.get('search', '').strip()
    selected_category = request.GET.get('category', '')
    selected_status = request.GET.get('status', '')

    if search:
        plans = plans.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search)
        )

    if selected_category:
        plans = plans.filter(category=selected_category)

    if selected_status:
        plans = plans.filter(status=selected_status)

    plans = plans.prefetch_related('exercises')
    logged_plan_ids = set(
        WorkoutSession.objects.filter(plan__in=plans)
        .values_list('plan_id', flat=True)
    )

    exercise_choices = Exercise.objects.filter(is_active=True).filter(
        Q(owner__isnull=True) |
        Q(owner=request.user)
    ).order_by('category', 'name')
    selected_exercise_ids = selected_exercise_ids or set()
    for exercise in exercise_choices:
        exercise.form_sets = (
            request.POST.get(f'sets_{exercise.pk}', exercise.default_sets)
            if plan_form and plan_form.is_bound
            else exercise.default_sets
        )
        exercise.form_repetitions = (
            request.POST.get(f'repetitions_{exercise.pk}', exercise.default_repetitions)
            if plan_form and plan_form.is_bound
            else exercise.default_repetitions
        )

    return {
        'plans': plans,
        'logged_plan_ids': logged_plan_ids,
        'search': search,
        'selected_category': selected_category,
        'selected_status': selected_status,
        'categories': WorkoutPlan.CATEGORY_CHOICES,
        'statuses': WorkoutPlan.STATUS_CHOICES,
        'exercise_choices': exercise_choices,
        'exercise_categories': Exercise.CATEGORY_CHOICES,
        'selected_exercise_ids': selected_exercise_ids,
        'plan_form': plan_form or WorkoutPlanForm(),
        'show_create_modal': request.GET.get('create') == '1' or bool(plan_form),
        'active_page': 'workout_plans',
    }


@login_required
def workout_list(request):
    return render(
        request,
        'workouts/workout_plan_list.html',
        _workout_plan_list_context(request)
    )


@login_required
def workout_history_redirect(request):
    return redirect('workout_list')


@login_required
def workout_create(request):
    if request.method != 'POST':
        return redirect(f"{reverse('workout_list')}?create=1")

    form = WorkoutPlanForm(request.POST)
    raw_ids = request.POST.getlist('selected_exercises')
    selection_error = None
    try:
        selected_ids = {int(value) for value in raw_ids}
    except (TypeError, ValueError):
        selected_ids = set()
        selection_error = 'One or more selected exercises are invalid.'

    if form.is_valid():
        if selection_error:
            form.add_error(None, selection_error)
        elif not selected_ids:
            form.add_error(None, 'Select at least one exercise for this workout.')
        else:
            selected_exercises = list(
                Exercise.objects.filter(
                    pk__in=selected_ids,
                    is_active=True,
                ).filter(
                    Q(owner__isnull=True) |
                    Q(owner=request.user)
                ).order_by('category', 'name')
            )

            if len(selected_exercises) != len(selected_ids):
                form.add_error(None, 'One or more selected exercises are unavailable.')
            else:
                exercise_settings = []
                for exercise in selected_exercises:
                    try:
                        sets = int(request.POST.get(
                            f'sets_{exercise.pk}',
                            exercise.default_sets,
                        ))
                        repetitions = int(request.POST.get(
                            f'repetitions_{exercise.pk}',
                            exercise.default_repetitions,
                        ))
                    except (TypeError, ValueError):
                        form.add_error(
                            None,
                            f'Enter valid sets and repetitions for {exercise.name}.',
                        )
                        break

                    if sets < 1 or repetitions < 0:
                        form.add_error(
                            None,
                            f'Check the sets and repetitions for {exercise.name}.',
                        )
                        break
                    if repetitions == 0 and exercise.default_duration == 0:
                        form.add_error(
                            None,
                            f'Enter repetitions for {exercise.name}.',
                        )
                        break

                    exercise_settings.append((exercise, sets, repetitions))

                if not form.errors:
                    with transaction.atomic():
                        plan = form.save(commit=False)
                        plan.user = request.user
                        plan.save()
                        for order, (exercise, sets, repetitions) in enumerate(exercise_settings):
                            WorkoutExercise.objects.create(
                                workout=plan,
                                exercise=exercise,
                                exercise_name=exercise.name,
                                sets=sets,
                                repetitions=repetitions,
                                duration=exercise.default_duration,
                                rest_time=exercise.default_rest_time,
                                order=order,
                            )

                    messages.success(request, 'Workout plan and exercises saved.')
                    return redirect('workout_detail', pk=plan.pk)

    return render(
        request,
        'workouts/workout_plan_list.html',
        _workout_plan_list_context(
            request,
            plan_form=form,
            selected_exercise_ids=selected_ids,
        ),
    )


@login_required
def workout_detail(request, pk):

    plan = get_object_or_404(
        WorkoutPlan.objects.prefetch_related(
            'exercises',
            'exercises__exercise'
        ),
        pk=pk,
        user=request.user
    )

    exercises = plan.exercises.all()
    session = WorkoutSession.objects.filter(plan=plan).order_by('-date', '-created_at').first()

    return render(
        request,
        'workouts/workout_detail.html',
        {
            'plan': plan,
            'exercises': exercises,
            'session': session,
            'active_page': 'workout_plans',
        }
    )


@login_required
def workout_edit(request, pk):

    plan = get_object_or_404(
        WorkoutPlan,
        pk=pk,
        user=request.user
    )

    if request.method == 'POST':
        form = WorkoutPlanForm(
            request.POST,
            instance=plan
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Workout plan updated successfully!'
            )

            return redirect(
                'workout_detail',
                pk=plan.pk
            )

    else:
        form = WorkoutPlanForm(instance=plan)

    return render(
        request,
        'workouts/workout_form.html',
        {
            'form': form,
            'plan': plan,
            'page_title': 'Edit Workout Plan',
            'button_text': 'Save Changes',
            'active_page': 'workout_plans',
        }
    )


@login_required
def workout_delete(request, pk):

    plan = get_object_or_404(
        WorkoutPlan,
        pk=pk,
        user=request.user
    )

    if request.method == 'POST':
        plan.delete()

        messages.success(
            request,
            'Workout plan deleted successfully.'
        )

        return redirect('workout_list')

    return render(
        request,
        'workouts/workout_confirm_delete.html',
        {'plan': plan, 'active_page': 'workout_plans'}
    )


@login_required
def workout_session_create(request):
    plan = None
    initial = {}

    if request.method == 'GET' and request.GET.get('plan'):
        plan = get_object_or_404(
            WorkoutPlan,
            pk=request.GET['plan'],
            user=request.user,
        )
        initial = {
            'plan': plan,
            'title': plan.title,
            'category': plan.category,
            'duration_minutes': plan.duration,
        }

    form = WorkoutSessionForm(
        request.POST if request.method == 'POST' else None,
        user=request.user,
        initial=initial,
    )

    if request.method == 'POST' and form.is_valid():
        session = form.save(commit=False)
        session.user = request.user

        with transaction.atomic():
            session.save()
            if session.plan:
                session.plan.status = 'Completed'
                session.plan.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Workout session recorded.')
        if session.plan_id:
            return redirect('workout_detail', pk=session.plan_id)
        return redirect('workout_list')

    return render(request, 'workouts/workout_session_form.html', {
        'form': form,
        'active_page': 'workout_plans',
    })


# ==========================================
# EXERCISE LIBRARY
# ==========================================

@login_required
def exercise_add(request, pk):

    plan = get_object_or_404(
        WorkoutPlan,
        pk=pk,
        user=request.user
    )

    exercises = Exercise.objects.filter(
        is_active=True
    ).filter(
        Q(owner__isnull=True) |
        Q(owner=request.user)
    )

    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '')
    difficulty = request.GET.get('difficulty', '')
    equipment = request.GET.get('equipment', '')
    favorites_only = request.GET.get('favorites') == '1'

    if search:
        exercises = exercises.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search) |
            Q(muscle_group__icontains=search)
        )

    if category:
        exercises = exercises.filter(category=category)

    if difficulty:
        exercises = exercises.filter(difficulty=difficulty)

    if equipment:
        exercises = exercises.filter(equipment=equipment)

    favorite_ids = set(
        ExerciseFavorite.objects.filter(
            user=request.user
        ).values_list('exercise_id', flat=True)
    )

    if favorites_only:
        exercises = exercises.filter(
            id__in=favorite_ids
        )

    if request.method == 'POST':

        selected_ids = request.POST.getlist(
            'selected_exercises'
        )

        if not selected_ids:
            messages.warning(
                request,
                'Please select at least one exercise.'
            )

            return redirect(
                'exercise_add',
                pk=plan.pk
            )

        valid_exercises = Exercise.objects.filter(
            id__in=selected_ids,
            is_active=True
        ).filter(
            Q(owner__isnull=True) |
            Q(owner=request.user)
        )

        if valid_exercises.count() != len(set(selected_ids)):
            messages.error(
                request,
                'One or more selected exercises are unavailable.'
            )

            return redirect(
                'exercise_add',
                pk=plan.pk
            )

        added_count = 0
        skipped_count = 0

        with transaction.atomic():

            existing_ids = set(
                plan.exercises.filter(
                    exercise__isnull=False
                ).values_list('exercise_id', flat=True)
            )

            for exercise in valid_exercises:

                if exercise.pk in existing_ids:
                    skipped_count += 1
                    continue

                prefix = str(exercise.pk)

                sets = request.POST.get(
                    f'sets_{prefix}',
                    exercise.default_sets
                )

                repetitions = request.POST.get(
                    f'repetitions_{prefix}',
                    exercise.default_repetitions
                )

                duration = request.POST.get(
                    f'duration_{prefix}',
                    exercise.default_duration
                )

                rest_time = request.POST.get(
                    f'rest_time_{prefix}',
                    exercise.default_rest_time
                )

                try:
                    sets = int(sets)
                    repetitions = int(repetitions)
                    duration = int(duration)
                    rest_time = int(rest_time)

                except (ValueError, TypeError):
                    messages.error(
                        request,
                        f'Invalid exercise settings for {exercise.name}.'
                    )
                    return redirect(
                        'exercise_add',
                        pk=plan.pk
                    )

                if (
                    sets < 1 or
                    repetitions < 0 or
                    duration < 0 or
                    rest_time < 0 or
                    (repetitions == 0 and duration == 0)
                ):
                    messages.error(
                        request,
                        f'Please check the settings for {exercise.name}.'
                    )

                    return redirect(
                        'exercise_add',
                        pk=plan.pk
                    )

                WorkoutExercise.objects.create(
                    workout=plan,
                    exercise=exercise,
                    exercise_name=exercise.name,
                    sets=sets,
                    repetitions=repetitions,
                    duration=duration,
                    rest_time=rest_time,
                    order=plan.exercises.count()
                )

                existing_ids.add(exercise.pk)
                added_count += 1

        if added_count:
            messages.success(
                request,
                f'{added_count} exercise(s) added to your workout!'
            )

        if skipped_count:
            messages.info(
                request,
                f'{skipped_count} duplicate exercise(s) were skipped.'
            )

        return redirect(
            'workout_detail',
            pk=plan.pk
        )

    context = {
        'plan': plan,
        'exercises': exercises,
        'search': search,
        'selected_category': category,
        'selected_difficulty': difficulty,
        'selected_equipment': equipment,
        'categories': Exercise.CATEGORY_CHOICES,
        'difficulties': Exercise.DIFFICULTY_CHOICES,
        'equipment_choices': Exercise.EQUIPMENT_CHOICES,
        'favorite_ids': favorite_ids,
    }

    return render(
        request,
        'workouts/exercise_select.html',
        context
    )



@login_required
def exercise_custom_create(request):

    workout_id = (
        request.POST.get('workout_id')
        if request.method == 'POST'
        else request.GET.get('workout')
    )

    plan = get_object_or_404(
        WorkoutPlan,
        pk=workout_id,
        user=request.user
    )

    if request.method == 'POST':

        form = ExerciseForm(request.POST, request.FILES)

        if form.is_valid():

            exercise = form.save(commit=False)
            exercise.owner = request.user
            exercise.save()

            messages.success(
                request,
                'Your custom exercise was created successfully!'
            )

            return redirect(
                'exercise_add',
                pk=plan.pk
            )

    else:
        form = ExerciseForm()

    return render(
        request,
        'workouts/custom_exercise_form.html',
        {
            'form': form,
            'plan': plan,
            'page_title': 'Create Custom Exercise',
        }
    )



@login_required
@require_POST
def exercise_toggle_favorite(request, pk):

    exercise = get_object_or_404(
        Exercise.objects.filter(is_active=True).filter(
            Q(owner__isnull=True) |
            Q(owner=request.user)
        ),
        pk=pk
    )

    favorite, created = ExerciseFavorite.objects.get_or_create(
        user=request.user,
        exercise=exercise
    )

    if not created:
        favorite.delete()
        messages.info(
            request,
            'Exercise removed from favorites.'
        )
    else:
        messages.success(
            request,
            'Exercise added to favorites!'
        )

    return redirect(
        'exercise_add',
        pk=request.POST.get('workout_id')
    )


# ==========================================
# WORKOUT EXERCISE MANAGEMENT
# ==========================================

@login_required
def exercise_edit(request, pk):

    exercise = get_object_or_404(
        WorkoutExercise,
        pk=pk,
        workout__user=request.user
    )

    if request.method == 'POST':

        form = WorkoutExerciseForm(
            request.POST,
            instance=exercise
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Exercise settings updated successfully!'
            )

            return redirect(
                'workout_detail',
                pk=exercise.workout.pk
            )

    else:
        form = WorkoutExerciseForm(instance=exercise)

    return render(
        request,
        'workouts/exercise_form.html',
        {
            'form': form,
            'plan': exercise.workout,
            'exercise': exercise,
            'page_title': 'Edit Exercise',
            'button_text': 'Save Changes',
        }
    )


@login_required
@require_POST
def exercise_delete(request, pk):

    exercise = get_object_or_404(
        WorkoutExercise,
        pk=pk,
        workout__user=request.user
    )

    workout_id = exercise.workout.pk

    exercise.delete()

    messages.success(
        request,
        'Exercise removed from your workout.'
    )

    return redirect(
        'workout_detail',
        pk=workout_id
    )


# ==========================================
# WORKOUT STATUS
# ==========================================

@login_required
@require_POST
def workout_update_status(request, pk):

    plan = get_object_or_404(
        WorkoutPlan,
        pk=pk,
        user=request.user
    )

    status = request.POST.get('status')

    allowed_statuses = dict(
        WorkoutPlan.STATUS_CHOICES
    )

    if status not in allowed_statuses:

        messages.error(
            request,
            'Invalid workout status.'
        )

        return redirect(
            'workout_detail',
            pk=plan.pk
        )

    if status == 'Completed' and not WorkoutSession.objects.filter(plan=plan).exists():
        messages.info(request, 'Log the workout session to mark this plan completed.')
        return redirect(f"{reverse('workout_session_create')}?plan={plan.pk}")

    if status != 'Completed' and WorkoutSession.objects.filter(plan=plan).exists():
        messages.error(request, 'A plan with a logged workout must remain completed.')
        return redirect('workout_detail', pk=plan.pk)

    plan.status = status
    plan.save(update_fields=['status', 'updated_at'])

    messages.success(
        request,
        'Workout status updated successfully!'
    )

    return redirect(
        'workout_detail',
        pk=plan.pk
    )