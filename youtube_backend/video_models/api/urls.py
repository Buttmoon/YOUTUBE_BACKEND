from django.urls import path
from . import views
urlpatterns = [
    path('get_videos/', views.get_videos),
    path('set_data_video_threads/', views.set_data_video_threads),
    path('increase_video_current_views/', views.increase_video_current_views),
    path('check_view_goal_achieved/', views.check_view_goal_achieved)
]

