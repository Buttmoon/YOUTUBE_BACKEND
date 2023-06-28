from django.contrib import admin
from .models import Machine, VideoData, Proxy, InWork, MachineStatus, \
    ErrorsFromBrowserAutomationStudio, UserProfile, BASFingerprint, FilterData, ClientUser, ClientTicket, LogData,\
    InWorkAccs


# Register your models here.


@admin.register(ClientTicket)
class ClientTicketAdmin(admin.ModelAdmin):
    list_filter = ["status"]
    search_fields = ["client", "title"]
    list_display = ["client", "title", "status", "created_at"]


@admin.register(ClientUser)
class FilterDataAdmin(admin.ModelAdmin):
    search_fields = ["name", "user", "machine"]
    list_filter = ["is_active"]
    list_display = ["name", "user", "machine", "is_active"]


@admin.register(FilterData)
class FilterDataAdmin(admin.ModelAdmin):
    search_fields = ['video__video_title', 'video__video_url']
    list_filter = ["is_active"]
    list_display = ["video", "add_by", "is_active", "created_at"]


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):

    list_display = ["updated_at", "ip_address", "is_active", "pay_date", "is_full", 'in_use_bas', 'command_status']


@admin.register(VideoData)
class VideoDataAdmin(admin.ModelAdmin):
    search_fields = ['video_title', 'video_url', "is_acc"]
    list_filter = ['search_by_filter', "acc_status", "machine", "status", "acc_machine"]
    list_display = ['video_title', 'video_url', 'created_by', 'views', 'current_view',
                    'threads', 'status', 'created_at', 'machine']


@admin.register(Proxy)
class ProxyAdmin(admin.ModelAdmin):
    empty_value_display = 'None'
    list_filter = ['linked_to_machine']
    search_fields = ['linked_to_machine', 'socket']
    list_display = ["linked_to_machine", "socket", "in_use", 'proxy_type', 'is_active', 'date_end']


@admin.register(InWork)
class InWorkAdmin(admin.ModelAdmin):
    search_fields = ['video__video_title', 'video__video_url']
    list_filter = ['machine', 'video__video_title']
    list_display = ['machine', 'video', 'thread_number']


@admin.register(InWorkAccs)
class InWorkAdmin(admin.ModelAdmin):
    search_fields = ['video__video_title', 'video__video_url']
    list_filter = ['machine', 'video__video_title']
    list_display = ['machine', 'video', 'thread_number']


@admin.register(MachineStatus)
class MachineStatusAdmin(admin.ModelAdmin):
    list_display = ['machine', 'cpu', 'ram']


@admin.register(ErrorsFromBrowserAutomationStudio)
class ErrorsFromBrowserAutomationStudioAdmin(admin.ModelAdmin):
    search_fields = ['video__video_title', 'video__video_url']
    list_display = ['created_at', 'updated_at', 'machine', 'video', 'error_type', 'number_of_errors']


@admin.register(UserProfile)
class UserModelAdmin(admin.ModelAdmin):
    list_display = ['user', 'user_role', 'last_name', 'first_name']


@admin.register(BASFingerprint)
class FingerprintAdmin(admin.ModelAdmin):
    search_fields = ['machine', 'value']
    list_filter = ['is_active']
    list_display = ['machine', 'value', 'is_active']


admin.site.register(LogData)
