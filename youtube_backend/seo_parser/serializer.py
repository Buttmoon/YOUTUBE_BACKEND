from rest_framework import serializers


class VideoUrlSerializer(serializers.Serializer):
    url = serializers.CharField()


class DataSerializer(serializers.Serializer):
    tag_title = serializers.CharField()
    tag_position = serializers.IntegerField()


class SeoBotSerializer(serializers.Serializer):
    views = serializers.IntegerField()
    result = serializers.BooleanField()
    data = DataSerializer(many=True)