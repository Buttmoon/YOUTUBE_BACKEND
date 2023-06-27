import datetime
import uuid

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserProfile(models.Model):
    class UserRole(models.TextChoices):
        ADMIN = 'ADMIN', _('Администратор')
        MANAGER = 'MANAGER', _('Менеджер')
        PAYED_USER = 'PAYED_USER', _('Пользователь с подпиской')
        FREE_USER = 'FREE_USER', _('Пользователь без подписки')

    user_role = models.CharField(
        max_length=30,
        choices=UserRole.choices,
        default=UserRole.FREE_USER
    )
    first_name = models.CharField(
        max_length=40
    )
    last_name = models.CharField(
        max_length=40
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_profile'
    )


class Machine(models.Model):
    class CommandStatus(models.TextChoices):
        WORK = 'WORK', _('Машина в работе')
        SERVICE = 'SERVICE', _('На обслуживании')
        STOP = 'STOP', _('Остановленна')
        ACCOUNT = 'ACCOUNT', _('Мащина под аккаунты')
        TRIGGER = 'TRIGGER'

    ip_address = models.CharField(
        primary_key=True,
        unique=True,
        max_length=17
    )
    port = models.IntegerField(
        null=True,
        blank=True
    )
    pas = models.TextField(
        blank=True,
        null=True
    )
    is_active = models.BooleanField(
        default=True
    )
    pay_date = models.DateField(
        default=timezone.now()
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    is_full = models.BooleanField(
        default=False
    )
    max_threads = models.IntegerField(
        blank=True,
        null=True
    )
    in_use = models.IntegerField(
        default=0
    )
    pay_date = models.DateField(
        null=True,
        blank=True
    )
    machine_license = models.UUIDField(
        default=uuid.uuid4
    )
    in_use_bas = models.IntegerField(
        default=0
    )
    is_acc_machine = models.BooleanField(
        default=False
    )
    is_client_machine = models.BooleanField(
        default=False
    )
    client = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    acc_on_machine = models.IntegerField(
        default=0
    )
    command_status = models.CharField(
        max_length=30,
        choices=CommandStatus.choices,
        default=CommandStatus.WORK
    )

    def __str__(self):
        return f'{self.ip_address}'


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
    linked_to_machine = models.ForeignKey(
        Machine,
        blank=True,
        null=True,
        on_delete=models.PROTECT
    )
    in_use = models.BooleanField(
        default=False
    )
    socket = models.TextField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f'{self.proxy_type}'


class VideoData(models.Model):
    class StatusModel(models.TextChoices):
        NEW = 'NEW', _('Новая')
        IN_PROCESSING = 'IN_PROCESSING', _('В обработке')
        IN_PROGRES = 'IN_PROGRES', _('В работе')
        END = 'END', _('Закончена')
        UPDATED = 'UPDATED', _('Обновлен')
        ON_STOP = 'ON_STOP', _('Остановлен пользователем')
        FILTER = 'FILTER', _('Включение/Отключение фильтрации')

    class ServerStatus(models.TextChoices):
        ACTIVE = 'ACTIVE'
        INACTIVE = 'INACTIVE'

    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='machine_for_video'
    )
    video_title = models.CharField(
        max_length=100
    )
    time_to_watch = models.IntegerField(
        default=0
    )
    video_url = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )
    is_acc = models.BooleanField(
        default=False
    )
    use_acc = models.IntegerField(
        default=0
    )
    acc_status = models.CharField(
        choices=StatusModel.choices,
        default=StatusModel.ON_STOP,
        max_length=20
    )
    acc_machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='acc_machine_for_video'
    )
    tag_for_search = models.CharField(
        max_length=255
    )
    tags_array = models.TextField(
        blank=True,
        null=True
    )
    views = models.IntegerField(
        default=0
    )
    current_view = models.IntegerField(
        default=0
    )
    threads = models.IntegerField(
        default=5
    )
    active_super_mode = models.BooleanField(
        default=False
    )
    bot_status = models.TextField(
        blank=True,
        null=True
    )
    status = models.CharField(
        choices=StatusModel.choices,
        default=StatusModel.NEW,
        max_length=20
    )
    search_by_filter = models.BooleanField(
        default=False
    )
    created_at = models.DateTimeField(
        default=datetime.datetime.today
    )
    comment = models.TextField(
        null=True,
        blank=True
    )
    is_cleaver_search = models.BooleanField(
        default=False
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='video_by_user'
    )
    video_on_client_machine = models.BooleanField(
        default=False
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='updated_by_user'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        blank=True,
        null=True
    )
    tag_before = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )
    server_status = models.CharField(
        max_length=255,
        choices=ServerStatus.choices,
        default=ServerStatus.ACTIVE
    )

    def __str__(self):
        return self.video_title


class InWork(models.Model):
    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE,
        blank=True,
        null=True
    )
    video = models.ForeignKey(
        VideoData,
        on_delete=models.CASCADE,
        related_name='video_at_work'
    )
    thread_number = models.IntegerField()
    proxy = models.ForeignKey(
        Proxy,
        on_delete=models.CASCADE,
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(
        default=timezone.now
    )


class InWorkAccs(models.Model):
    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE,
        blank=True,
        null=True
    )
    video = models.ForeignKey(
        VideoData,
        on_delete=models.CASCADE,
        related_name='video_at_threads'
    )
    thread_number = models.IntegerField()
    proxy = models.ForeignKey(
        Proxy,
        on_delete=models.CASCADE,
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(
        default=timezone.now
    )


class MachineStatus(models.Model):
    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE
    )
    cpu = models.FloatField(
        blank=True,
        null=True
    )
    ram = models.FloatField(
        blank=True,
        null=True
    )

    def __str__(self):
        return self.machine


class ErrorsFromBrowserAutomationStudio(models.Model):
    class TypeBASError(models.TextChoices):
        NOT_FOUND_ERROR = 'NOT_FOUND_ERROR', _('Не найдено')
        FINGERPRINT_ERROR = 'FINGERPRINT_ERROR', _('Ошибка отпечатка браузера')
        COOKIES_ERROR = 'COOKIES_ERROR', _('Ошибка связаная с куки')
        PROXY_ERROR = 'PROXY_ERROR', _('Ошибка с прокси')
        ON_LOAD_ERROR = 'ON_LOAD_ERROR', _('Ошибка загрузки страницы')
        ON_INCREASE_ERROR = 'ON_INCREASE_ERROR', _('Ошибка увеличения колличества просмотров')
        UNKNOWN_ERROR = 'UNKNOWN_ERROR', _('Неизвестная ошибка')

    machine = models.ForeignKey(
        Machine,
        null=True,
        blank=True,
        on_delete=models.CASCADE
    )
    video = models.ForeignKey(
        VideoData,
        blank=True,
        null=True,
        on_delete=models.CASCADE,
        related_name='error_to_video'
    )
    error_type = models.CharField(
        max_length=255,
        choices=TypeBASError.choices,
        default=TypeBASError.UNKNOWN_ERROR
    )
    error_text = models.TextField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    number_of_errors = models.IntegerField(
        default=1
    )


class VideoToMachine(models.Model):
    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE
    )
    video = models.ForeignKey(
        VideoData,
        on_delete=models.CASCADE
    )


class BASFingerprint(models.Model):
    pay_date = models.DateField()
    is_active = models.BooleanField(
        default=True
    )
    machine = models.ForeignKey(
        Machine,
        blank=True,
        null=True,
        on_delete=models.CASCADE
    )
    value = models.TextField()
    created_at = models.DateField(
        default=datetime.datetime.now
    )


class FilterData(models.Model):
    video = models.OneToOneField(
        VideoData,
        on_delete=models.CASCADE
    )
    add_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='filter_added'
    )
    update_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='filter_updated'
    )
    is_active = models.BooleanField(
        default=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    time_start = models.TimeField(
        auto_now=True
    )
    time_end = models.TimeField(
        null=True,
        blank=True
    )


class ClientUser(models.Model):
    name = models.CharField(
        max_length=255
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    contact_filed = models.TextField(
        blank=True,
        null=True
    )
    machine = models.ForeignKey(
        Machine,
        blank=True,
        null=True,
        on_delete=models.CASCADE
    )
    is_active = models.BooleanField(
        default=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )


class ClientTicket(models.Model):
    class StatusModel(models.TextChoices):
        NEW = 'NEW', _('Новая')
        IN_PROGRES = 'IN_PROGRES', _('В работе')
        END = 'END', _('Закончена')

    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    title = models.CharField(
        max_length=255
    )
    message = models.TextField()
    contact_data = models.TextField()
    site_answer = models.TextField(
        blank=True,
        null=True
    )
    status = models.CharField(
        max_length=30,
        choices=StatusModel.choices,
        default=StatusModel.NEW
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        blank=True,
        null=True,
        editable=True
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        blank=True,
        null=True,
        editable=True
    )


class LogData(models.Model):
    last_log = models.DateTimeField()

    def __str__(self):
        return self.last_log
