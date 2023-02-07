from rest_framework import serializers

from ..models import VideoData, InWork, Machine, Proxy


class VideoDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoData
        fields = "__all__"


class CountOfViewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoData
        fields = ["current_view"]


class InWorkSerializer(serializers.ModelSerializer):
    machine = serializers.CharField(source='machine.ip_address')
    proxy = serializers.CharField(source='proxy.socket')

    class Meta:
        model = InWork
        fields = ["id", "machine", "proxy", "thread_number", "created_at"]


class GetRequestVideoDataSerializer(serializers.ModelSerializer):
    video_at_work = InWorkSerializer(many=True, read_only=True)

    class Meta:
        model = VideoData
        fields = '__all__'
