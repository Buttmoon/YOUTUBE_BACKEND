from django.urls import path
from . import views_user_api
from seo_parser import parse_data_view

urlpatterns = [
    path('list_video/', views_user_api.list_video),
    path('get_all_video/', views_user_api.get_all_video),
    path('stop_video/', views_user_api.stop_video),
    path('update_video/', views_user_api.update_video),
    path('add_video/', views_user_api.add_video),
    path('parse_seo_data/', parse_data_view.get_data),
    path('add_machine/', views_user_api.add_machine),
    path('add_fingerprint/', views_user_api.add_fingerprint),
    path('get_all_machine/', views_user_api.get_all_machine),
    path('increase_pay_day/', views_user_api.increase_pay_day),
    path('get_user_data/', views_user_api.get_user_data),
    path('upload_file/', views_user_api.FileUploadView.as_view()),
    path('set_proxy_false/', views_user_api.set_proxy_false),
    path('set_account_to_video/', views_user_api.set_account_to_video),
    path('remove_proxy/', views_user_api.remove_proxy),
    path('set_video_filter/<video_id>/', views_user_api.set_video_filter),
    path('get_current_video_data/<video_title>/', views_user_api.get_current_video_data),
    # ticket
    path("create_ticket/", views_user_api.create_ticket),
    path("get_tickets/", views_user_api.get_tickets)
]
