from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Machine, VideoData, Proxy, InWork, MachineStatus, \
    ErrorsFromBrowserAutomationStudio, User, BASFingerprint


# Register your models here.


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = ["ip_address", "is_active", "pay_date", "is_full"]


@admin.register(VideoData)
class VideoDataAdmin(admin.ModelAdmin):
    search_fields = ['video_title', 'video_url']
    list_display = ['video_title', 'video_url', 'views', 'current_view',
                    'threads', 'status', 'created_at']


@admin.register(Proxy)
class ProxyAdmin(admin.ModelAdmin):
    empty_value_display = 'None'
    list_filter = ['linked_to_machine']
    search_fields = ['linked_to_machine', 'socket']
    list_display = ["linked_to_machine", "socket", "in_use", 'proxy_type', 'is_active', 'date_end']


@admin.register(InWork)
class InWorkAdmin(admin.ModelAdmin):
    search_fields = ['video__video_title', 'video__video_url']
    list_display = ['machine', 'video', 'thread_number']


@admin.register(MachineStatus)
class MachineStatusAdmin(admin.ModelAdmin):
    list_display = ['machine', 'cpu', 'ram']


@admin.register(ErrorsFromBrowserAutomationStudio)
class ErrorsFromBrowserAutomationStudioAdmin(admin.ModelAdmin):
    search_fields = ['video__video_title', 'video__video_url']
    list_display = ['created_at', 'updated_at', 'machine', 'video', 'error_type', 'number_of_errors']


@admin.register(User)
class UserModelAdmin(UserAdmin):
    list_display = ['admin', 'staff', 'username', 'email', 'user_role']


@admin.register(BASFingerprint)
class FingerprintAdmin(admin.ModelAdmin):
    search_fields = ['machine', 'value']
    list_filter = ['is_active']
    list_display = ['machine', 'value', 'is_active']