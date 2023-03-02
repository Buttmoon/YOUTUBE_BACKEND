import datetime
import uuid

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    def create_user(self, email, username, password=None):
        if not email:
            raise ValueError('Users must have an email address')

        user = self.model(
            username=username,
            password=password,
        )

        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_staffuser(self, email,  username, password):
        user = self.create_user(
            email=email,
            username=username,
            password=password,
        )
        user.staff = True
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password):
        """
        Creates and saves a superuser with the given email and password.
        """
        user = self.create_user(
            email=email,
            username=username,
            password=password,
        )
        user.is_superuser = True
        user.staff = True
        user.admin = True
        user.save(using=self._db)
        return user


class User(AbstractUser):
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
    first_name = None
    last_name = None
    date_joined = None
    staff = models.BooleanField(default=False)
    admin = models.BooleanField(default=False)

    objects = UserManager()

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    @property
    def is_staff(self):
        return self.staff

    @property
    def is_admin(self):
        return self.admin


class Machine(models.Model):
    ip_address = models.CharField(
        primary_key=True,
        unique=True,
        max_length=17
    )
    port = models.IntegerField(
        null=True,
        blank=True
    )
    is_active = models.BooleanField(
        default=True
    )
    created_at = models.DateTimeField(
        default=timezone.now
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
        default=uuid.uuid4,
        editable=False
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
    max_in_use = models.IntegerField()
    in_use = models.IntegerField(
        blank=True,
        null=True
    )
    country = models.CharField(
        max_length=200
    )
    is_linked = models.BooleanField(
        default=False
    )
    socket = models.CharField(
        max_length=20
    )
    login = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )
    password = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    def __str__(self):
        return f'{self.proxy_type} {self.socket}'


class VideoData(models.Model):
    class StatusModel(models.TextChoices):
        NEW = 'NEW', _('Новая')
        IN_PROCESSING = 'IN_PROCESSING', _('В обработке')
        IN_PROGRES = 'IN_PROGRES', _('В роботе')
        END = 'END', _('Закончена')
        UPDATED = 'UPDATED', _('Обновлен')
        ON_STOP = 'ON_STOP', _('Остановлен пользователем')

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
        default=True
    )
    created_at = models.DateField(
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


class Cookies(models.Model):
    data = models.TextField()
    in_use = models.BooleanField(
        default=False
    )
    in_work = models.ForeignKey(
        InWork,
        null=True,
        blank=True,
        on_delete=models.PROTECT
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
        default=timezone.now
    )
    updated_at = models.DateTimeField(
        default=timezone.now
    )
    number_of_errors = models.IntegerField(
        default=0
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
