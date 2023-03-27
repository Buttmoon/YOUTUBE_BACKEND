import time
from rest_framework.decorators import api_view
from rest_framework.response import Response

from seo_parser.parse_data_view import seo_data_by_url
from video_models.models import VideoData
from celery import shared_task


@shared_task
def create_task(video_url, pk):
    seo_data_by_url(video_url, pk)
    time.sleep(60 * 60 * 4)
    return True


@api_view(['GET'])
def start_cleaver_search(request, video_id):
    try:
        video = VideoData.objects.get(pk=video_id)
        setattr(video,'is_cleaver_search', True)
        video.save()
    except:
        return Response({'result': False, 'msg': 'No such video'})

    task = create_task.delay(video.video_url, video.pk)

    return Response({'result': True, "task_id": task.id})


# @api_view(['GET'])
# def stop_cleaver_search(request, video_id):
#     return Response({'result': True})