from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import GoalForm, GoalProgressForm
from .models import Goal


@login_required
def goal_list(request):
    form = GoalForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        goal = form.save(commit=False)
        goal.user = request.user
        goal.save()
        messages.success(request, 'Your goal was saved.')
        return redirect('goal_list')

    goals = Goal.objects.filter(user=request.user)
    return render(request, 'goals/goal_list.html', {
        'goals': goals,
        'form': form,
        'active_page': 'goals',
    })


@login_required
@require_POST
def goal_update(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    form = GoalProgressForm(request.POST, instance=goal)

    if form.is_valid():
        form.save()
        messages.success(request, 'Goal progress updated.')
    else:
        messages.error(request, 'Enter a valid progress value and status.')

    return redirect('goal_list')


@login_required
@require_POST
def goal_delete(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    goal.delete()
    messages.success(request, 'Goal deleted.')
    return redirect('goal_list')
