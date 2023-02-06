from django.contrib import admin
from .models import Machine, VideoData, Proxy, InWork, Cookies, MachineStatus ,\
                        ErrorsFromBrowserAutomationStudio


# Register your models here.


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = ["ip_address", "is_active", "pay_date", "is_full"]


@admin.register(VideoData)
class VideoDataAdmin(admin.ModelAdmin):
    list_display = ['video_title', 'views', 'current_view',
                    'threads', 'status', 'created_at']


@admin.register(Proxy)
class ProxyAdmin(admin.ModelAdmin):
    list_display = ["in_use", "max_in_use", 'proxy_type', 'is_active', 'date_end',
                    'is_linked', 'country']


@admin.register(InWork)
class InWorkAdmin(admin.ModelAdmin):
    list_display = ['machine', 'video', 'thread_number',]


@admin.register(Cookies)
class CookiesAdmin(admin.ModelAdmin):
    list_display = ['pk', 'in_use']


@admin.register(MachineStatus)
class MachineStatusAdmin(admin.ModelAdmin):
    list_display = ['machine', 'cpu', 'ram']


@admin.register(ErrorsFromBrowserAutomationStudio)
class ErrorsFromBrowserAutomationStudioAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'machine', 'video']