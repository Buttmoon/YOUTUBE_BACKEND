import datetime

import requests
from django.db.models import Q
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from video_models.api.serializers import VideoDataSerializer, ErrorsFromBrowserAutomationStudioSerializer, \
    VideoTitlesSerializer
from video_models.models import VideoData, InWork, Proxy, Machine, BASFingerprint, LogData


@extend_schema_view(
    post=extend_schema(
        description='Админская конфигурация',
    ),
)
@api_view(['GET'])
def send_fingerprints(request):
    machines = Machine.objects.filter(is_active=True)
    if machines:
        for machine in machines:
            url = f'http://{machine.pk}:{machine.port}/api/v1/set_fingerprint/{BASFingerprint.objects.get(machine=machine).value}/'
            try:
                answer = requests.get(url).json()
            except Exception as ex:
                return Response({"result": False, "msg": "Нет связи с сервером", "Error": ex})

    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Админская конфигурация',
    ),
)
@api_view(['GET'])
def trigger_update_video_data(request):
    machines = Machine.objects.filter(is_active=True)
    if machines:
        for machine in machines:
            data_log = None

            try:
                data_log = LogData.objects.get(machine=machine)

            except Exception as ex:
                print(ex)

            url = f'http://{machine.pk}:{machine.port}/api/v1/get_videos/'
            try:
                answer = requests.get(url).json()
            except Exception as ex:
                return Response({"result": False, "msg": "Нет связи с сервером", "Error": ex})

            if answer.get('data'):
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

    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Админская конфигурация',
    ),
)
@api_view(['GET'])
def re_setup_machine(request):
    VideoData.objects.filter(status='IN_PROGRES').update(status='NEW')
    VideoData.objects.filter(status='UPDATED').update(status='NEW')
    VideoData.objects.filter(acc_status='IN_PROGRES').update(acc_status='NEW')
    VideoData.objects.filter(acc_status='UPDATED').update(acc_status='NEW')
    Machine.objects.filter(command_status='WORK').update(command_status='SERVICE')

    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Админская конфигурация',
    ),
)
@api_view(['GET'])
def re_setup_curr_machine(request, machine_id):
    VideoData.objects.filter(machine_id=machine_id, status='IN_PROGRES').update(status='NEW')
    VideoData.objects.filter(machine_id=machine_id, status='UPDATED').update(status='NEW')
    VideoData.objects.filter(acc_machine_id=machine_id, acc_status='IN_PROGRES').update(acc_status='NEW')
    VideoData.objects.filter(acc_machine_id=machine_id, acc_status='UPDATED').update(acc_status='NEW')
    Machine.objects.filter(pk=machine_id, command_status='WORK', is_acc_machine=False).update(command_status='SERVICE')

    return Response({"result": True}, status=status.HTTP_200_OK)


@api_view(['GET'])
def send_trigger_to_server(request):
    Machine.objects.filter(is_active=True).update(
        command_status='TRIGGER'
    )
    return Response({"result": True}, status=status.HTTP_200_OK)


@api_view(['GET'])
def clean_videos(request):
    VideoData.objects.filter(status__in=['ON_STOP', 'END']).delete()
    return Response({"result": True}, status=status.HTTP_200_OK)
