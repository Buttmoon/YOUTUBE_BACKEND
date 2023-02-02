from django.contrib import admin
from .models import Machine, VideoData, Proxy
# Register your models here.


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = ["ip_address", "port", "is_active", "video_in_use"]


@admin.register(VideoData)
class VideoDataAdmin(admin.ModelAdmin):
    list_display = ['title', 'views', 'current_view', 'threads', 'active_super_mode']


@admin.register(Proxy)
class ProxyAdmin(admin.ModelAdmin):
    list_display = ['proxy_type', 'is_active', 'date_end', 'machine', 'country']
