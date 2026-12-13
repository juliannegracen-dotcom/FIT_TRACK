from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Exercise, ExerciseFavorite


@login_required
def exercise_list(request):
    exercises = Exercise.objects.filter(is_active=True).filter(
        Q(owner__isnull=True) | Q(owner=request.user)
    )
    search = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    difficulty = request.GET.get('difficulty', '')
    equipment = request.GET.get('equipment', '')
    favorites_only = request.GET.get('favorites') == '1'

    if search:
        exercises = exercises.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(muscle_group__icontains=search)
        )
    if category:
        exercises = exercises.filter(category=category)
    if difficulty:
        exercises = exercises.filter(difficulty=difficulty)
    if equipment:
        exercises = exercises.filter(equipment=equipment)

    favorite_ids = set(
        ExerciseFavorite.objects.filter(user=request.user)
        .values_list('exercise_id', flat=True)
    )
    if favorites_only:
        exercises = exercises.filter(pk__in=favorite_ids)

    return render(request, 'exercise_library/exercise_list.html', {
        'exercises': exercises,
        'search': search,
        'selected_category': category,
        'selected_difficulty': difficulty,
        'selected_equipment': equipment,
        'favorites_only': favorites_only,
        'favorite_ids': favorite_ids,
        'categories': Exercise.CATEGORY_CHOICES,
        'difficulties': Exercise.DIFFICULTY_CHOICES,
        'equipment_choices': Exercise.EQUIPMENT_CHOICES,
        'active_page': 'exercise_library',
    })


@login_required
@require_POST
def toggle_favorite(request, pk):
    exercise = get_object_or_404(
        Exercise.objects.filter(is_active=True).filter(
            Q(owner__isnull=True) | Q(owner=request.user)
        ),
        pk=pk,
    )
    favorite, created = ExerciseFavorite.objects.get_or_create(
        user=request.user,
        exercise=exercise,
    )

    if not created:
        favorite.delete()
        messages.info(request, 'Exercise removed from favorites.')
    else:
        messages.success(request, 'Exercise added to favorites.')

    return redirect('exercise_library')
