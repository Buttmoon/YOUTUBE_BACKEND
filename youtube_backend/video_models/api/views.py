from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .serializers import VideoDataSerializer
from ..models import VideoData, InWork


@api_view(['GET'])
def get_videos(request):
    print('Take video data')
    queryset = VideoData.objects.filter(status='NEW')
    serializer = VideoDataSerializer(queryset, many=True)
    print(serializer.data)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def set_data_video_threads(request):
    print(request.data['data'])
    for data in request.data['data']:
        video_array = {
            'id': data.split(':')[0],
            'video_title': data.split(':')[1],
            'video_url': data.split(':')[2] + data.split(':')[3],
            'main_tag': data.split(':')[4],
            'tags_array': data.split(':')[5],
            'views': data.split(':')[6],
            'current_view': data.split(':')[7],
            'search_by_filter': data.split(':')[8],
            'thread_number': data.split(':')[9]
        }
        video = VideoData.objects.get(pk=int(video_array['id']))
        setattr(video, 'status', 'IN_PROGRES')
        video.save()
        InWork.objects.create(
            video=video,
            thread_number=int(video_array['thread_number'])
        )
    return Response(request.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def increase_video_current_views(request):
    video = VideoData.objects.get(pk=int(request.data['video_id'][0]))
    setattr(video, 'current_view', video.current_view+1)
    video.save()

    return Response(status=status.HTTP_200_OK)


@api_view(['POST'])
def check_view_goal_achieved(request):
    video = VideoData.objects.get(pk=int(request.data['video_id'][0]))
    if video.current_view >= video.views:
        InWork.objects.filter(pk=video.pk).delete()
        return Response({"result": True}, status=status.HTTP_200_OK)
    else:
        return Response({"result": False}, status=status.HTTP_200_OK)
