from django.db import models
from django.contrib.auth.models import User


# Create your models here.
class SendNotification(models.Model):
    name = models.CharField(
        max_length=255
    )
    description = models.TextField()
    is_active = models.BooleanField(
        default=True
    )
    days_delay = models.IntegerField(
        default=1
    )
    user_to_send = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='Send_message_to'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='creater'
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='updater'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        editable=False,
        verbose_name="Created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        editable=False,
        verbose_name="Updated"
    )

    def __str__(self):
        return f'{self.name} , {self.created_by}'
