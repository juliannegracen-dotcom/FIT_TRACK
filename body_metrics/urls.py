from django.urls import path

from . import views


urlpatterns = [
    path('', views.metric_list, name='body_metric_list'),
    path('<int:pk>/delete/', views.metric_delete, name='body_metric_delete'),
]
