from django.urls import path
from . import views

urlpatterns = [
    path("trigger_machine/", views.trigger_machine),
    path("multi_request/<machine_license>/", views.multi_request),
]
