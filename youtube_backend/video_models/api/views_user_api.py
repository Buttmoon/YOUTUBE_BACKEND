import calendar
import datetime

from django.db.models import Q
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .serializers import VideoDataSerializer, GetRequestVideoDataSerializer, \
    ResultTrueForSwagger, VideoOnUpdateSerializerSerializer, \
    VideoIdSerializerSerializer, MachineSerializer, AddMachineSerializer, BASFingerprintSerializer, IncreasePayDateSerializer
from ..models import VideoData, InWork, Machine


# client part
@extend_schema_view(
    get=extend_schema(
        description='Получить все видео',
        responses=GetRequestVideoDataSerializer(many=True)
    ),
)
@api_view(['GET'])
def get_all_video(request):
    print("all")
    all_video = VideoData.objects.all()
    serializer = GetRequestVideoDataSerializer(all_video, many=True)
    return Response({"result": serializer.data}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Остановить конкретное видео',
        request=VideoIdSerializerSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
def stop_video(request):
    try:
        video = VideoData.objects.get(pk=request.data['video_id'])
    except:
        return Response({"result": False, "Error": "No such video"}, status=status.HTTP_400_BAD_REQUEST)
    setattr(video, 'status', 'ON_STOP')
    video.save()
    machine = Machine.objects.get(pk=video.machine)
    Machine.objects.filter(pk=video.machine).update(
        in_use=machine.in_use-video.threads,
        is_full=False
    )
    InWork.objects.filter(video=video.pk).delete()

    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Обновить конкретное видео',
        request=VideoOnUpdateSerializerSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
def update_video(request):
    video = VideoData.objects.get(pk=request.data['video_id'])
    setattr(video, 'tag_for_search', request.data['main_tag'])
    setattr(video, 'tags_array', request.data['tags_array'])
    setattr(video, 'threads', request.data['threads'])
    setattr(video, 'status', 'UPDATED')
    setattr(video, 'comment', request.data['comment'])
    video.save()

    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Добавление нового видео',
        request=VideoDataSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
def add_video(request):
    new_video = request.data

    new_video['tag_for_search'] = new_video['main_tag']
    serializer = VideoDataSerializer(data=new_video, many=False)
    serializer.is_valid(raise_exception=True)

    if serializer.create():
        return Response({"result": True}, status=status.HTTP_200_OK)

    return Response({"result": False, "msg": "Not enough free threads"})


@extend_schema_view(
    post=extend_schema(
        description='Регистрация машины в системе',
        request=MachineSerializer,
        responses=AddMachineSerializer
    ),
)
@api_view(['POST'])
def add_machine(request):
    serializer = MachineSerializer(data=request.data, many=False)
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response({"result": True, "license": serializer.data['machine_license']}, status=status.HTTP_200_OK)


@extend_schema_view(
    get=extend_schema(
        description='Получить активные машины',
        responses=MachineSerializer(many=True)
    ),
)
@api_view(['GET'])
def get_all_machine(request):
    queryset = Machine.objects.filter(is_active=True)
    serializer = MachineSerializer(data=queryset, many=True)
    serializer.is_valid(raise_exception=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Регистрация машины в системе',
        request=BASFingerprintSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
def add_fingerprint(request):
    serializer = BASFingerprintSerializer(data=request.data, many=False)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Машина или отпечаток оплачены на определенный срок',
        request=IncreasePayDateSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
def increase_pay_day(request):
    serializer = IncreasePayDateSerializer(data=request.data, many=False)
    serializer.is_valid(raise_exception=True)
    serializer.update()
    return Response({"result": True}, status=status.HTTP_200_OK)