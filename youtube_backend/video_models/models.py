from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class Machine(models.Model):
    ip_address = models.GenericIPAddressField(
        primary_key=True,
        unique=True
    )
    port = models.IntegerField()
    is_active = models.BooleanField(
        default=True
    )
    created_at = models.DateTimeField(
        default=timezone.now
    )
    video_in_use = models.ForeignKey(
        'VideoData',
        blank=True,
        null=True,
        on_delete=models.PROTECT
    )
    threads = models.IntegerField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f'{self.ip}:{self.port}'


class Proxy(models.Model):

    class ProxyTypes(models.TextChoices):
        HTTP = 'http', _('http')
        HTTPS = 'https', _('https')
        SOCKS5 = 'socks5', _('socks5')
        AUTO = 'auto', _('auto')

    proxy_type = models.CharField(
        max_length=30,
        choices=ProxyTypes.choices,
        default=ProxyTypes.AUTO
    )
    is_active = models.BooleanField(
        default=True
    )
    date_add = models.DateTimeField(
        default=timezone.now
    )
    date_end = models.DateTimeField(
        blank=True,
        null=True
    )
    machine = models.ForeignKey(
        Machine,
        blank=True,
        null=True,
        on_delete=models.PROTECT
    )
    max_in_use = models.IntegerField()
    in_use = models.IntegerField()
    country = models.CharField(
        max_length=200
    )

    def __str__(self):
        return f'{self.proxy_type} {self.ip}:{self.port}'


class VideoData(models.Model):
    class StatusModel(models.TextChoices):
        NEW = 'NEW', _('Новая')
        IN_PROGRES = 'IN_PROGRES', _('В роботе')
        PAUSE = 'PAUSE', _('На паузе')
        END = 'END', _('Закончена')

    title = models.CharField(
        max_length=100
    )
    video_url = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )
    tag_for_search = models.CharField(
        max_length=255
    )
    tags_array = models.TextField(
        blank=True,
        null=True
    )
    views = models.IntegerField()
    current_view = models.IntegerField(
        blank=True,
        null=True
    )
    threads = models.IntegerField()
    active_super_mode = models.BooleanField(
        default=False
    )
    status = models.CharField(
        choices=StatusModel.choices,
        default=StatusModel.NEW,
        max_length=20
    )

    def __str__(self):
        return self.title