from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

admin.site.site_header = 'FIT TRACK Admin'
admin.site.site_title = 'FIT TRACK Admin'
admin.site.index_title = 'Management Dashboard'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', include('dashboard.urls')),
    path('workouts/', include('workouts.urls')),
    path('exercises/', include('exercise_library.urls')),
    path('progress/', include('progress.urls')),
    path('goals/', include('goals.urls')),
    path('body-metrics/', include('body_metrics.urls')),
    path('reports/', include('reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
