from django.urls import path
from . import views_bas_api


urlpatterns = [
    path('get_videos/', views_bas_api.get_videos),
    path('set_data_video_threads/', views_bas_api.set_data_video_threads),
    path('increase_video_current_views/', views_bas_api.increase_video_current_views),
    path('check_view_goal_achieved/', views_bas_api.check_view_goal_achieved),
    path('get_updated_videos/', views_bas_api.get_updated_videos),
    path('set_updated_video_data/', views_bas_api.set_updated_video_data),
    path('on_error/', views_bas_api.on_error),
    path('get_fingerprint/', views_bas_api.get_fingerprint),
    path('get_rand_proxy/', views_bas_api.get_rand_proxy),
    path('current_threads_on_machine/', views_bas_api.current_threads_on_machine),
    path('check_active_video/<machine_license>/', views_bas_api.check_active_video),
    path('check_no_active_video/<machine_license>/', views_bas_api.check_active_video),
    path('get_acc_video/<machine_license>/', views_bas_api.get_acc_video),
    path('up_acc_view/<machine_license>/', views_bas_api.up_acc_view),
    path('get_machine_command_status/<machine_license>/', views_bas_api.get_machine_command_status),
    path('get_fileter_videos/<machine_license>/', views_bas_api.get_fileter_videos),
    path('stop_filter/<machine_license>/', views_bas_api.stop_filter)
]

