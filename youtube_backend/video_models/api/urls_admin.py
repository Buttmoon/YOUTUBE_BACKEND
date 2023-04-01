from django.urls import path
from . import views_admin


urlpatterns = [
    path("set_all_to_new/", views_admin.set_all_to_new, name="start_search"),
]
