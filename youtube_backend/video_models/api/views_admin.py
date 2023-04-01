from django.db.models import Q
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from video_models.api.serializers import VideoDataSerializer, ErrorsFromBrowserAutomationStudioSerializer, \
    VideoTitlesSerializer
from video_models.models import VideoData, InWork, Proxy, Machine, BASFingerprint


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def set_all_to_new(request):
    VideoData.objects.filter('IN_PROGRES').update('NEW')
    VideoData.objects.filter('UPDATED').update('NEW')
    return Response({"result": True}, status=status.HTTP_200_OK)
