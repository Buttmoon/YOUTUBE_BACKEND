import time

from video_models import models
from . import serializers
from django.db.models import Q
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone


def update_video_views(data):
    for video in data:
        curr_video = models.VideoData.objects.get(pk=video['video_id'])
        setattr(curr_video, 'views', video['views'])
        curr_video.save()
    return True


def change_video_status(data):
    video_datas = serializers.ChangeVideoStatus(data, many=True).data
    for video in video_datas:
        curr_video = models.VideoData.objects.get(pk=video['video_id'])
        setattr(curr_video, 'status', video['status'])
        curr_video.save()
    return True


def update_errors(data, machine):
    error_datas = data
    for error in error_datas:
        try:
            exist_errors = models.ErrorsFromBrowserAutomationStudio.objects.get(
                video_id=error['video_id'],
                error_text=error['error_text'],
            )
            setattr(exist_errors, 'number_of_errors', error['number_of_errors'])
            exist_errors.save()
        except Exception as ex:
            print(ex)
            models.ErrorsFromBrowserAutomationStudio.objects.create(
                machine=machine,
                video=models.VideoData.objects.get(pk=error['video_id']),
                error_type=error['error_type'],
                error_text=error['error_text'],
                number_of_errors=error['number_of_errors']
            )

    return True


def update_video_threads(data, machine):
    models.InWork.objects.filter(machine=machine).delete()

    for video in data:
        models.InWork.objects.create(
            machine=machine,
            video=models.VideoData.objects.get(pk=video['video_id']),
            thread_number=video['thread_number']
        )

    return False


# multi_request
@api_view(['POST'])
def multi_request(request, machine_license):
    # update server data
    errors = request.data.get('errors')
    changed_video_status = request.data.get('changed_video_status')
    change_video_views = request.data.get('change_video_views')
    video_threads = request.data.get('video_threads')
    get_current_place = request.data.get('in_use')
    curr_machine = models.Machine.objects.get(machine_license=machine_license)

    if errors:
        update_errors(errors, curr_machine)
    if changed_video_status:
        change_video_status(changed_video_status)
    if change_video_views:
        update_video_views(change_video_views)
    if video_threads:
        update_video_threads(video_threads, curr_machine)
    if get_current_place:
        setattr(curr_machine, 'in_use_bas', get_current_place)
        curr_machine.save()

    # send server data
    get_new_videos = serializers.ServersideVideoDataSerializer(models.VideoData.objects.filter(
        machine=curr_machine,
        status='NEW'), many=True).data

    get_updated_video = serializers.ServersideVideoDataSerializer(
        models.VideoData.objects.filter(machine=curr_machine, status='UPDATED'),
        many=True
    ).data

    get_stop_video = models.VideoData.objects.filter(status__in=['ON_STOP', 'END'],
                                                     server_status='ACTIVE',
                                                     machine=curr_machine)
    # check videos_on stop
    if len(get_stop_video) != 0:
        for video in get_stop_video:
            setattr(video, 'server_status', 'INACTIVE')
            video.save()

    get_stop_video = serializers.ServersideVideoDataSerializer(
        get_stop_video,
        many=True
    ).data

    response = {
        "new_videos": get_new_videos,
        "updated_videos": get_updated_video,
        "stop_videos": get_stop_video
    }

    return Response({"result": True, "data": response}, status=status.HTTP_200_OK)


# control settings
@api_view(['GET'])
def trigger_machine(request, machine_license):
    machine = models.Machine.objects.get(machine_license=machine_license)
    if machine.command_status == 'TRIGGER':
        setattr(machine,'command_status', 'WORK')
        return Response({"result": True}, status=status.HTTP_200_OK)

    return Response({'result': False}, status=status.HTTP_200_OK)

