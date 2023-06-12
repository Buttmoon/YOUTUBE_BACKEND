import calendar
import datetime

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from video_models import models


class ServersideVideoDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.VideoData
        fields = "__all__"


class ChangeVideoStatus(serializers.Serializer):
    video_id = serializers.IntegerField()
    status = serializers.CharField()
