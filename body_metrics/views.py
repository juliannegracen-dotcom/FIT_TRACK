from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BodyMetricForm
from .models import BodyMetric


@login_required
def metric_list(request):
    form = BodyMetricForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        metric = form.save(commit=False)
        metric.user = request.user
        metric.save()
        messages.success(request, 'Body metrics saved.')
        return redirect('body_metric_list')

    metrics = BodyMetric.objects.filter(user=request.user)
    latest = metrics.first()

    return render(request, 'body_metrics/metric_list.html', {
        'form': form,
        'metrics': metrics[:30],
        'latest': latest,
        'active_page': 'body_metrics',
    })


@login_required
@require_POST
def metric_delete(request, pk):
    metric = get_object_or_404(BodyMetric, pk=pk, user=request.user)
    metric.delete()
    messages.success(request, 'Metric entry deleted.')
    return redirect('body_metric_list')
