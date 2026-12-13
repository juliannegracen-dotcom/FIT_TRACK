from django.urls import path

from . import views


urlpatterns = [
    path('', views.progress_overview, name='progress_overview'),
]
