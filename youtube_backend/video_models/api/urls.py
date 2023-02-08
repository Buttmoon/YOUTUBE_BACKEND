from django.urls import path
from . import views
urlpatterns = [
    path('get_videos/', views.get_videos),
    path('set_data_video_threads/', views.set_data_video_threads),
    path('increase_video_current_views/', views.increase_video_current_views),
    path('check_view_goal_achieved/', views.check_view_goal_achieved),
    path('get_all_video/', views.get_all_video),
    path('stop_video/', views.stop_video),
    path('update_video/', views.update_video),
    path('get_updated_videos/', views.get_updated_videos),
    path('add_video/', views.add_video),
    path('set_updated_video_data/', views.set_updated_video_data)
]

