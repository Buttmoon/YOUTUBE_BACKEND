from django.urls import path

from task.api.views import manage_items
from . import views_user_api
from . import views_bas_api
from seo_parser import parse_data_view

urlpatterns = [
    path('get_videos/', views_bas_api.get_videos),
    path('set_data_video_threads/', views_bas_api.set_data_video_threads),
    path('increase_video_current_views/', views_bas_api.increase_video_current_views),
    path('check_view_goal_achieved/', views_bas_api.check_view_goal_achieved),
    path('get_all_video/', views_user_api.get_all_video),
    path('stop_video/', views_user_api.stop_video),
    path('update_video/', views_user_api.update_video),
    path('get_updated_videos/', views_bas_api.get_updated_videos),
    path('add_video/', views_user_api.add_video),
    path('set_updated_video_data/', views_bas_api.set_updated_video_data),
    path('on_error/', views_bas_api.on_error),
    path('parse_seo_data/', parse_data_view.get_data),
    path('add_machine/', views_user_api.add_machine),
    path('add_fingerprint/', views_user_api.add_fingerprint),
    path('get_all_machine/', views_user_api.get_all_machine),
    path('increase_pay_day/', views_user_api.increase_pay_day),
    path('get_fingerprint/', views_bas_api.get_fingerprint),
    path('get_user_data/', views_user_api.get_user_data),
    path('upload_file/', views_user_api.FileUploadView.as_view()),
    path('get_rand_proxy/', views_bas_api.get_rand_proxy),
    path('set_proxy_false/', views_user_api.set_proxy_false)
]

