import os

from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.http.multipartparser import MultiPartParser
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status, views
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from video_models.api import serializers
from video_models import models


# new_video
def filter_pagination_video(limit: int, offset: int, data=None):
    qs = models.VideoData.objects.filter(**data).order_by('-id')

    paginator = Paginator(qs, limit)
    qs = qs[offset:offset+limit]
    body = {
        "num_pages": paginator.num_pages,
        "data": serializers.GetRequestVideoDataSerializer(qs, many=True).data
    }
    return body


def filter_via_search_value(limit: int, offset: int, search_value: str, data=None):
    qs_by_title = models.VideoData.objects.filter(**data, video_title__icontains=search_value).order_by('-id')
    qs_by_tag = models.VideoData.objects.filter(**data, tag_for_search__icontains=search_value).order_by('-id')

    qs = qs_by_title if qs_by_title else qs_by_tag
    paginator = Paginator(qs, limit)
    qs = qs[offset:offset + limit]
    body = {
        "num_pages": paginator.num_pages,
        "record_count": paginator.count,
        "data": serializers.GetRequestVideoDataSerializer(qs, many=True).data
    }

    return body


@extend_schema_view(
    post=extend_schema(
        description='Получить лист архивных видео с использованием фильтра и пагинации',
        request=serializers.VideoListSerializer(many=False),
        responses=serializers.VideoListAnswerSerializer(many=False)
    ),
)
@api_view(['POST'])
def list_archive_video(request):
    user = User.objects.get(username=request.user)

    limit = 10
    offset = 0
    data = {
        "status__in": ['END', 'ON_STOP']
    }

    try:
        data['machine_id'] = models.ClientUser.objects.get(user=user).machine_id
    except Exception as ex:
        print(ex)
    if request.data.get('limit'):
        limit = request.data.get('limit')
    if request.data.get('offset'):
        offset = request.data.get('offset')
    if request.data.get('machine'):
        data['machine_id'] = request.data.get('machine')

    if not request.data.get('search_value'):
        response = filter_pagination_video(limit, offset, data)
    else:
        response = filter_via_search_value(limit, offset, request.data.get('search_value'), data)

    return Response(response, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Получить лист архивных видео с использованием фильтра и пагинации',
        request=serializers.VideoListSerializer(many=False),
        responses=serializers.VideoListAnswerSerializer(many=False)
    ),
)
@api_view(['POST'])
def list_active_video(request):
    user = User.objects.get(username=request.user)

    limit = 10
    offset = 0
    data = {
        "status__in": ('NEW', 'UPDATED', 'IN_PROGRES')
    }

    try:
        data['machine_id'] = models.ClientUser.objects.get(user=user).machine_id
    except Exception as ex:
        print(ex)
    if request.data.get('limit'):
        limit = request.data.get('limit')
    if request.data.get('offset'):
        offset = request.data.get('offset')
    if request.data.get('machine'):
        data['machine_id'] = request.data.get('machine')
    if not request.data.get('search_value'):
        response = filter_pagination_video(limit, offset, data)
    else:
        response = filter_via_search_value(limit, offset, request.data.get('search_value'), data)

    return Response(response, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Получить лист видео с использованием фильтра и пагинации',
        request=serializers.VideoListFilterSerializer(many=False),
        responses=serializers.VideoListAnswerSerializer(many=False)
    ),
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def list_filter_video(request):
    user = User.objects.get(username=request.user)

    limit = 10
    offset = 0
    data = {}

    try:
        data['machine_id'] = models.ClientUser.objects.get(user=user).machine_id
    except Exception as ex:
        print(ex)

    if request.data.get('limit'):
        limit = request.data.get('limit')
    if request.data.get('offset'):
        offset = request.data.get('offset')
    if request.data.get('status'):
        data['status'] = request.data.get('status')
    if request.data.get('machine'):
        data['machine_id'] = request.data.get('machine')

    if not request.data.get('search_value'):
        response = filter_pagination_video(limit, offset, data)
    else:
        response = filter_via_search_value(limit, offset, request.data.get('search_value'), data)

    return Response(response, status=status.HTTP_200_OK)


# client part
@extend_schema_view(
    get=extend_schema(
        description='Получить все видео',
        responses=serializers.GetRequestVideoDataSerializer(many=True)
    ),
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_video(request):
    user = User.objects.get(username=request.user)
    try:
        client_machine = models.ClientUser.objects.get(user=user).machine_id
        queryset = models.VideoData.objects.filter(machine_id=client_machine, video_on_client_machine=True).order_by('-id')
        serializer = serializers.GetRequestVideoDataSerializer(queryset, many=True)
        return Response({"result": serializer.data}, status=status.HTTP_200_OK)
    except Exception as ex:
        print(ex)

    queryset = models.VideoData.objects.filter(video_on_client_machine=False).order_by('-id')
    serializer = serializers.GetRequestVideoDataSerializer(queryset, many=True)
    return Response({"result": serializer.data}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Остановить конкретное видео',
        request=serializers.VideoIdSerializerSerializer,
        responses=serializers.ResultTrueForSwagger
    ),
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def stop_video(request):
    try:
        video = models.VideoData.objects.get(pk=request.data['video_id'])
    except Exception as ex:
        return Response({"result": False, "message": "Видео не существует", "msg": f'{ex}'},
                        status=status.HTTP_400_BAD_REQUEST)

    setattr(video, 'status', 'ON_STOP')
    video.save()
    machine = models.Machine.objects.get(pk=video.machine)
    value = 0
    if video.threads > 0:
        value = machine.in_use - video.threads
    else:
        value = machine.in_use

    is_full = True

    if value < machine.in_use:
        is_full = False

    models.Machine.objects.filter(pk=video.machine).update(
        in_use=value,
        is_full=is_full
    )
    models.InWork.objects.filter(video_id=video.pk).delete()

    return Response({"result": True}, status=status.HTTP_200_OK)


# on update
@extend_schema_view(
    post=extend_schema(
        description='Обновить конкретное видео',
        request=serializers.VideoOnUpdateSerializerSerializer,
        responses=serializers.ResultTrueForSwagger
    ),
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_video(request):
    user = User.objects.get(username=request.user)
    video = models.VideoData.objects.get(pk=request.data['video_id'])

    if video.tag_for_search != request.data['main_tag']:
        setattr(video, 'tag_before', video.tag_for_search)
        setattr(video, 'tag_for_search', request.data['main_tag'])
        if video.acc_status == 'IN_PROGRES':
            setattr(video,'acc_status', 'UPDATED')
    setattr(video, 'tags_array', request.data['tags_array'])
    # if video.threads != request.data['threads']:
    #     machine = models.Machine.objects.get(pk=video.machine)
    #     if video.threads > request.data['threads']:
    #         dif = video.threads - request.data['threads']
    #         setattr(machine, 'in_use', machine.in_use - dif)
    #
    #     else:
    #         dif = request.data['threads'] - video.threads
    #         setattr(machine, 'in_use', machine.in_use + dif)
    #     if machine.in_use > machine.max_threads:
    #         return Response({"result": False, "mag": "To many threads was setup"}, status=status.HTTP_200_OK)
    #     machine.save()
    #     setattr(video, 'threads', request.data['threads'])

    setattr(video, 'status', 'UPDATED')
    setattr(video, 'comment', request.data['comment'])
    setattr(video, 'updated_by', user)
    video.save()
    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Добавление нового видео',
        request=serializers.VideoDataSerializer,
        responses=serializers.ResultTrueForSwagger
    ),
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_video(request):
    new_video = request.data
    user = User.objects.get(username=request.user)
    try:
        client_machine = models.ClientUser.objects.get(user=user).machine
        new_video['tag_for_search'] = new_video['main_tag']
        new_video['created_by'] = user.pk

        check = models.VideoData.objects.filter(video_url=new_video['video_url'])
        if len(check) != 0:
            return Response({"result": False, "msg": "Already exist"})

        serializer = serializers.VideoDataSerializer(data=new_video, many=False)
        serializer.is_valid(raise_exception=True)
        if serializer.client_create(client_machine.pk):
            return Response({"result": True}, status=status.HTTP_200_OK)
        else:
            return Response({"result": False, "msg": "Not enough free threads"})
    except Exception as ex:
        print(ex)

    new_video['tag_for_search'] = new_video['main_tag']
    new_video['created_by'] = user.pk

    serializer = serializers.VideoDataSerializer(data=new_video, many=False)
    serializer.is_valid(raise_exception=True)

    if serializer.create():
        return Response({"result": True}, status=status.HTTP_200_OK)

    return Response({"result": False, "msg": "Not enough free threads"})


@extend_schema_view(
    get=extend_schema(
        description='Получить активные машины',
        responses=serializers.MachineSerializer(many=True)
    ),
)
@api_view(['GET'])
def get_all_machine(request):
    user = User.objects.get(username=request.user)
    try:
        models.ClientUser.objects.get(user=user)
        queryset = models.Machine.objects.filter(client=user)
        serializer = serializers.MachineSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as ex:
        print(ex)
    queryset = models.Machine.objects.filter(is_active=True, is_client_machine=False)
    serializer = serializers.MachineSerializer(queryset, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema_view(
    get=extend_schema(
        description='Получение данных пользователя',
        responses=serializers.UserSerializerResponse
    ),
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_data(request):
    user = User.objects.get(username=request.user)

    queryset = models.UserProfile.objects.get(user=int(user.pk))
    serializer = serializers.UserSerializer(queryset, many=False)
    serializer = serializers.UserSerializerResponse({"result": True, "data": serializer.data}, many=False)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Включить/отключить продвижение через аккаунт',
        request=serializers.VideoDataIdSerializer,
        responses=serializers.ResultTrueForSwagger
    ),
)
@api_view(['POST'])
def set_account_to_video(request):
    video_pk = request.data['id']
    try:
        video = models.VideoData.objects.get(pk=video_pk)

        if video.acc_status == 'NEW':
            setattr(video, 'is_acc', False)
            setattr(video, 'acc_status', 'ON_STOP')
            video.save()
            return Response({"result": True}, status=status.HTTP_200_OK)

        if not video.acc_machine:
            acc_machines = models.Machine.objects.filter(is_acc_machine=True)
            _machine_acc = False
            for machine in acc_machines:
                if machine.in_use_bas < machine.max_threads - 2:
                    _machine_acc = machine
                    break
            if _machine_acc:
                setattr(video, 'acc_machine', _machine_acc)
            else:
                return ({"result": False, "msg": "На машинах нет места под аккаунты"})

        setattr(video, 'is_acc', True)
        setattr(video, 'acc_status', 'NEW')
        video.save()
    except Exception as ex:
        return Response({"result": False, "msg": "Видео не существует", "error": f'{ex}'},
                        status=status.HTTP_400_BAD_REQUEST)

    return Response({"result": True}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def set_video_filter(request, video_id):
    try:
        video = models.VideoData.objects.get(pk=video_id)
    except Exception as ex:
        return Response({"result": False, "data": {
            "video_id": video_id,
            "msg": "Видео не существует",
            "error": f'{ex}'
        }})
    filter_status = not video.search_by_filter

    try:
        filter_obj = models.FilterData.objects.get(video=video)
        setattr(filter_obj, 'update_by', request.user)
        setattr(filter_obj, 'is_active', filter_status)
        filter_obj.save()
    except Exception as ex:
        print(ex)
        filter_obj = models.FilterData(
            video=video,
            is_active=filter_status,
            add_by=request.user
        )
        filter_obj.save()

    setattr(video, "search_by_filter", filter_status)
    setattr(video, "status", 'FILTER')
    if video.acc_status == 'IN_PROGRES':
        setattr(video, "acc_status", 'FILTER')
    video.save()

    return Response({"result": True, "data": {"video_id": video_id, "filter_status": filter_status}})


# replace this to the admin view
# class FileUploadView(views.APIView):
#     parser_classes = (MultiPartParser,)
#
#     def post(self, request, format=None, id=None, ):
#         if 'file' not in request.data:
#             return Response({"result": False, "Error": "Empty content"})
#         file = request.data['file']
#         if str(file).endswith('.txt'):
#             with open(file.name, 'wb+') as destination:
#                 for chunk in file.chunks():
#                     destination.write(chunk)
#             machine = ""
#             with open(file.name, 'r') as destination:
#                 for line in destination:
#                     if line.startswith('server'):
#                         socket = line.split('=')[1]
#                         machine = models.Machine.objects.filter(ip_address=socket.split(':')[0],
#                                                          port=socket.split(':')[1]).first()
#
#                         if 'action' in request.data:
#                             if request.data['action'] == 'None':
#                                 models.Proxy.objects.filter(linked_to_machine=None).delete()
#                                 return Response({'result': True, 'msg': 'None machine proxy deleted'})
#                             elif request.data['action'] == 're-setup':
#                                 models.Proxy.objects.filter(linked_to_machine=machine).delete()
#                             else:
#                                 return Response({'result': False, 'msg': 'Action doesnt find'})
#                     else:
#                         models.Proxy.objects.create(
#                             linked_to_machine=machine,
#                             socket=line
#                         )
#
#             os.remove(str(file))
#         return Response({"result": True}, status=status.HTTP_201_CREATED)
#
#
# @api_view(['POST'])
# def remove_proxy(request):
#     data = request.data
#     machine = models.Machine.objects.get(ip_address=data['machine_id']).pk
#     models.Proxy.objects.filter(linked_to_machine=machine).delete()
#
#     return Response({"result": True})
#
#
# @api_view(['GET'])
# def set_proxy_false(request):
#     models.Proxy.objects.filter(in_use=True).update(
#         in_use=False
#     )
#     return Response({"result": True})
#
#
# # --->
