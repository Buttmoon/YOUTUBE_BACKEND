from django.urls import path
from . import views_user_api
from seo_parser import parse_data_view

urlpatterns = [
    path('list_filter_video/', views_user_api.list_filter_video),
    path('list_active_video/', views_user_api.list_active_video),
    path('list_archive_video/', views_user_api.list_archive_video),
    path('get_all_video/', views_user_api.get_all_video),
    path('stop_video/', views_user_api.stop_video),
    path('update_video/', views_user_api.update_video),
    path('add_video/', views_user_api.add_video),
    path('parse_seo_data/', parse_data_view.get_data),
    path('get_all_machine/', views_user_api.get_all_machine),
    path('get_user_data/', views_user_api.get_user_data),
    path('set_account_to_video/', views_user_api.set_account_to_video),
    path('set_video_filter/<video_id>/', views_user_api.set_video_filter),
    path('transfer_or_restart_video/<video_id>/', views_user_api.transfer_or_restart_video),

    path('stop_video_filter/<video_id>/', views_user_api.stop_video_filter),
    path('trigger_error_notification/', views_user_api.trigger_error_notification),

    # path('upload_file/', views_user_api.FileUploadView.as_view()),
]
