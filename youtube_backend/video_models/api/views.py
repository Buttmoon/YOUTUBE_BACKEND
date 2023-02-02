from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .serializers import VideoDataSerializer
from ..models import VideoData
import asyncio

from bas_remote import BasRemoteClient
from bas_remote import Options




@api_view(['POST'])
def get_video_data_for_search(request):
    video_data = VideoData.objects.filter(status='IN_PROGRES').first()
    serializer = VideoDataSerializer(video_data, many=False)

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def update_video_data(request):
    video = VideoData.objects.get(pk=request.data['video_id'])
    setattr(video, 'current_view', getattr(video, 'current_view')+1)
    video.save()
    return Response(status=status.HTTP_200_OK)


@api_view(['POST'])
def get_views(request):
    video_data = VideoData.objects.filter(status='IN_PROGRES').first()
    serializer = VideoDataSerializer(video_data, many=False)
    return Response({'current_view': serializer.data['current_view']}, status=status.HTTP_200_OK)