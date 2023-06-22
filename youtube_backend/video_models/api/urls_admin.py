from django.urls import path
from . import views_admin


urlpatterns = [
    path("set_all_to_new/", views_admin.set_all_to_new, name="start_search"),
    path("set_account_to_new/", views_admin.set_account_to_new, name="start_search"),
    path("re_setup_machine/", views_admin.re_setup_machine, name="start_search"),
    path("send_trigger_to_server/", views_admin.send_trigger_to_server, name="start_search"),
    path("clean_videos/", views_admin.clean_videos),
    path("re_setup_curr_machine/<machine_id>/", views_admin.re_setup_curr_machine)
]
