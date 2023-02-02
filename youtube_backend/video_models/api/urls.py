from django.urls import path
from . import views
urlpatterns = [
    path('get_video_data_for_search/', views.get_video_data_for_search),
    path('update_video_data/', views.update_video_data),
    path('get_views/', views.get_views)
]