from django.urls import path
from . import views_admin


urlpatterns = [
    path("re_setup_machine/", views_admin.re_setup_machine, name="start_search"),
    path("send_trigger_to_server/", views_admin.send_trigger_to_server, name="start_search"),
    path("clean_videos/", views_admin.clean_videos),
    path("re_setup_curr_machine/<machine_id>/", views_admin.re_setup_curr_machine),
    path("trigger_update_video_data/", views_admin.trigger_update_video_data),
    path("send_fingerprints/", views_admin.send_fingerprints),

]
