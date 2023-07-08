import datetime
import time

import requests
from django.db.models import Q
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from video_models.api.serializers import VideoDataSerializer, ErrorsFromBrowserAutomationStudioSerializer, \
    VideoTitlesSerializer
from video_models.models import VideoData, InWork, Proxy, Machine, BASFingerprint, LogData, \
    ErrorsFromBrowserAutomationStudio


@extend_schema_view(
    post=extend_schema(
        description='Админская конфигурация',
    ),
)
@api_view(['GET'])
def send_fingerprints(request):
    machines = Machine.objects.filter(is_active=True)
    data = []
    if machines:
        for machine in machines:
            url = f'http://{machine.pk}/api/v1/set_fingerprint/{BASFingerprint.objects.get(machine=machine).value}/'
            try:
                answer = requests.get(url).json()
            except Exception as ex:
                data.append(machine.pk)

    return Response({"result": True, "no_active_machine": data}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Админская конфигурация',
    ),
)
@api_view(['GET'])
def trigger_update_video_data(request):
    machines = Machine.objects.filter(is_active=True)
    not_active = []
    not_errors = []
    if machines:
        for machine in machines:
            data_log = None

            try:
                data_log = LogData.objects.get(machine=machine)

            except Exception as ex:
                print(ex)

            time.sleep(0.200)
            url = f'http://{machine.pk}/api/v1/get_videos/'
            try:
                answer = requests.get(url).json()
            except Exception as ex:
                setattr(machine, 'is_active', False)
                machine.save()
                not_active.append(machine.pk)
                answer = {}

            if answer.get('data'):
                Machine.objects.filter(pk=machine.pk).update(
                    in_use=answer['count'],
                    is_full=True if answer['count'] >= machine.max_threads else False
                )
                for video in answer['data']:
                    VideoData.objects.filter(
                        pk=video['id']
                    ).update(
                        current_view=video['views']
                    )
                if not data_log:
                    LogData.objects.create(
                        machine=machine
                    )
                else:
                    setattr(data_log, 'last_log', datetime.datetime.now().time())
                    data_log.save()

            time.sleep(0.200)
            url = f'http://{machine.pk}/api/v1/get_errors/'
            try:
                error_answer = requests.get(url).json()
                if error_answer.get('data'):
                    for error in error_answer['data']:
                        try:
                            check_error = ErrorsFromBrowserAutomationStudio.objects.filter(
                                machine=machine,
                                video_id=error['video_site_id'],
                                error_type=error['error_type'],
                                error_text=error['error_text'],
                            ).first()
                            if check_error:
                                curr_count = check_error.number_of_errors
                                setattr(check_error, 'number_of_errors', error['number_of_errors'])
                                check_error.save()

                            else:
                                try:
                                    new_error = ErrorsFromBrowserAutomationStudio(
                                        machine=machine,
                                        video_id=error['video_site_id'],
                                        error_type=error['error_type'],
                                        error_text=error['error_text'],
                                        number_of_errors=error['number_of_errors']
                                    )
                                    new_error.save()
                                except:
                                    new_error = ErrorsFromBrowserAutomationStudio(
                                        machine=machine,
                                        video_id=error['video_site_id'],
                                        error_text=error['error_text'],
                                        error_type='UNKNOWN_ERROR',
                                        number_of_errors=error['number_of_errors']
                                    )
                                    new_error.save()
                        except:
                            try:
                                check_error = ErrorsFromBrowserAutomationStudio.objects.filter(
                                    machine=machine,
                                    video_id=error['video_site_id'],
                                    error_text=error['error_text'],
                                    error_type='UNKNOWN_ERROR',
                                ).first()
                                if check_error:
                                    curr_count = check_error.number_of_errors
                                    setattr(check_error, 'number_of_errors', error['number_of_errors'])
                                    check_error.save()
                                else:
                                    new_error = ErrorsFromBrowserAutomationStudio(
                                        machine=machine,
                                        video_id=error['video_site_id'],
                                        error_text=error['error_text'],
                                        error_type='UNKNOWN_ERROR',
                                        number_of_errors=error['number_of_errors']
                                    )
                                    new_error.save()
                            except:
                                pass
            except Exception as ex:
                machine.save()
                not_errors.append({"machine":machine.pk, "msg": f'{ex}'})

    return Response({"result": True, "not_up_videos": not_active, "not_up_errors": not_errors }, status=status.HTTP_200_OK)


@api_view(['GET'])
def clean_videos(request):
    VideoData.objects.filter(status__in=['ON_STOP', 'END']).delete()
    return Response({"result": True}, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_data_by_server(request, machine_id):
    machine = Machine.objects.get(pk=machine_id)
    count_threads = 0
    if machine.is_acc_machine:
        qs = VideoData.objects.filter(acc_status='NEW', status__in=('IN_PROGRES', 'FILTER'), acc_machine=machine_id)
        for video in qs:
            count_threads += 2
    else:
        qs = VideoData.objects.filter(status__in=('IN_PROGRES', 'FILTER'), machine_id=machine_id)
        for video in qs:
            count_threads += video.threads

    return Response({"count_threads": count_threads})


@api_view(['GET'])
def re_setup_acc_machine(request, machine_id):
    machine = Machine.objects.get(pk=machine_id)
    qs = VideoData.objects.filter(acc_status='NEW', status__in=('IN_PROGRES', 'FILTER'), acc_machine=machine)
    videos = []
    url = f'http://{machine_id}/api/v1/re_set_up/'

    for video in qs:
        videos.append({
            "video_title": video.video_title,
            "site_id": video.pk,
            "tag_for_search": video.tag_for_search,
            "count_threads": 2,
            "views": video.views,
            "tags_array": video.tags_array,
            "search_by_filter": video.search_by_filter
        })

    answer = requests.post(url, videos).json()

    return Response({"result": answer, "videos": videos, "qs": qs.count()})
