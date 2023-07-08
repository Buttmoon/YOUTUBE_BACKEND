from django.urls import path
from . import views_admin


urlpatterns = [
    path("clean_videos/", views_admin.clean_videos),
    path("trigger_update_video_data/", views_admin.trigger_update_video_data),
    path("send_fingerprints/", views_admin.send_fingerprints),
    path("send_fingerprints/", views_admin.send_fingerprints),
    path("get_data_by_server/<machine_id>/", views_admin.get_data_by_server),
    path("re_setup_acc_machine/<machine_id>/", views_admin.re_setup_acc_machine),

]
