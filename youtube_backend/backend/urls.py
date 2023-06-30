from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularSwaggerView, SpectacularAPIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from video_models.views import run_task, get_status

urlpatterns = [
    path('api/v1/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/v1/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('admin/', admin.site.urls),
    path('api/v1/', include('video_models.api.urls_user')),
    # path('api/v1/', include('video_models.api.urls_bas')),
    path('api/v1/',  include('video_models.api.urls_tasks')),
    path('api/admin/',  include('video_models.api.urls_admin')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path("tasks/", run_task, name="run_task"),
    path("tasks/<task_id>/", get_status, name="get_status"),
    path("machine/", include('video_models.serverside_api.urls'), name="serverside-api")
]