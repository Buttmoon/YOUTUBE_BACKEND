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
        description='Админская конфигурация',
    ),
)
@api_view(['GET'])
def set_all_to_new(request):
    VideoData.objects.filter(status='IN_PROGRES').update(status='NEW')
    VideoData.objects.filter(status='UPDATED').update(status='NEW')
    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Админская конфигурация',
    ),
)
@api_view(['GET'])
def set_account_to_new(request):
    VideoData.objects.filter(acc_status='IN_PROGRES').update(status='NEW')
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
    Machine.objects.filter(command_status='WORK', is_acc_machine=False).update(command_status='SERVICE')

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
