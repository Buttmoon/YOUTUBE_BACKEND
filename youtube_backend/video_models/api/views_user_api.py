import datetime
import os

from django.contrib.auth.models import User
from django.core.paginator import Paginator
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status, views
from rest_framework.decorators import api_view, permission_classes
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .serializers import VideoDataSerializer, GetRequestVideoDataSerializer, \
    ResultTrueForSwagger, VideoOnUpdateSerializerSerializer, \
    VideoIdSerializerSerializer, MachineSerializer, BASFingerprintSerializer, \
    IncreasePayDateSerializer, AnswerMachineSerializer, UserSerializer, UserSerializerResponse, VideoDataIdSerializer, \
    ClientTicketSerializer, ClientTicketResponse, VideoListSerializer
from ..models import VideoData, InWork, Machine, UserProfile, Proxy, FilterData, ClientUser, ClientTicket


@extend_schema_view(
    post=extend_schema(
        description='Получить лист видео с использованием фильтра и пагинации',
        request=VideoListSerializer(many=False),
        responses=GetRequestVideoDataSerializer(many=True)
    ),
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def list_video(request):
    user = User.objects.get(username=request.user)

    limit = 20
    offset = 0
    if request.data.get('limit'):
        limit = request.data.get('limit')
    if request.data.get('offset'):
        offset = request.data.get('offset')

    try:
        client_machine = ClientUser.objects.get(user=user).machine
        if not request.data.get('search_value'):
            paginator = Paginator(VideoData.objects.filter(machine=client_machine,
                                                           video_on_client_machine=True).order_by('-id'), limit)
            queryset = VideoData.objects.filter(machine=client_machine,
                                                video_on_client_machine=True).order_by('-id')[offset:limit]

            serializer = GetRequestVideoDataSerializer(queryset, many=True)

            return Response({"result": {"data": serializer.data, "page_numbers": paginator.num_pages}},
                            status=status.HTTP_200_OK)
        else:

            paginator_by_name = Paginator(VideoData.objects.filter(machine=client_machine,
                                                                   video_on_client_machine=True,
                                                                   video_title__icontains=request.data.get(
                                                                       'search_value')).order_by('-id'), limit)
            paginator_by_tag = Paginator(VideoData.objects.filter(machine=client_machine,
                                                                  video_on_client_machine=True,
                                                                  tag_for_search__icontains=request.data.get(
                                                                      'search_value')).order_by('-id'), limit)
            queryset_by_name = VideoData.objects.filter(machine=client_machine,
                                                        video_on_client_machine=True,
                                                        video_title__icontains=request.data.get(
                                                            'search_value')).order_by('-id')[offset:limit]
            queryset_by_tag = VideoData.objects.filter(machine=client_machine,
                                                       video_on_client_machine=True,
                                                       tag_for_search__icontains=request.data.get(
                                                           'search_value')).order_by('-id')[offset:limit]
            response = {
                "page_numbers_by_name": paginator_by_name.num_pages,
                "page_numbers_by_tag": paginator_by_tag.num_pages,
                "data_by_name": GetRequestVideoDataSerializer(queryset_by_name, many=True).data,
                "data_by_tag": GetRequestVideoDataSerializer(queryset_by_tag, many=True).data,
            }

            return Response({"result": response}, status=status.HTTP_200_OK)

    except Exception as ex:
        print(ex)
    if not request.data.get('search_value'):
        paginator = Paginator(VideoData.objects.filter(video_on_client_machine=False).order_by('-id'), limit)
        queryset = VideoData.objects.filter(video_on_client_machine=False).order_by('-id')[offset:offset+limit]

        serializer = GetRequestVideoDataSerializer(queryset, many=True)
        return Response({"result": {"data": serializer.data, "page_numbers": paginator.num_pages}},
                        status=status.HTTP_200_OK)

    paginator_by_name = Paginator(VideoData.objects.filter(video_title__icontains=request.data.get(
                                                               'search_value')).order_by('-id'), limit)
    paginator_by_tag = Paginator(VideoData.objects.filter(video_on_client_machine=False,
                                                          tag_for_search__icontains=request.data.get(
                                                              'search_value')).order_by('-id'), limit)
    queryset_by_name = VideoData.objects.filter(video_on_client_machine=False,
                                                video_title__icontains=request.data.get(
                                                    'search_value')).order_by('-id')[offset:offset+limit]
    queryset_by_tag = VideoData.objects.filter(video_on_client_machine=False,
                                               tag_for_search__icontains=request.data.get(
                                                   'search_value')).order_by('-id')[offset:offset+limit]
    response = {
        "page_numbers_by_name": paginator_by_name.num_pages,
        "page_numbers_by_tag": paginator_by_tag.num_pages,
        "data_by_name": GetRequestVideoDataSerializer(queryset_by_name, many=True).data,
        "data_by_tag": GetRequestVideoDataSerializer(queryset_by_tag, many=True).data,
    }

    return Response({"result": response}, status=status.HTTP_200_OK)


# client part
@extend_schema_view(
    get=extend_schema(
        description='Получить все видео',
        responses=GetRequestVideoDataSerializer(many=True)
    ),
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_video(request):
    user = User.objects.get(username=request.user)
    try:
        client_machine = ClientUser.objects.get(user=user).machine
        queryset = VideoData.objects.filter(machine=client_machine, video_on_client_machine=True).order_by('-id')
        serializer = GetRequestVideoDataSerializer(queryset, many=True)
        return Response({"result": serializer.data}, status=status.HTTP_200_OK)
    except:
        pass

    queryset = VideoData.objects.filter(video_on_client_machine=False).order_by('-id')
    serializer = GetRequestVideoDataSerializer(queryset, many=True)
    return Response({"result": serializer.data}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Остановить конкретное видео',
        request=VideoIdSerializerSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def stop_video(request):
    try:
        video = VideoData.objects.get(pk=request.data['video_id'])
    except Exception as ex:
        return Response({"result": False, "Error": "No such video", "msg": f'{ex}'},
                        status=status.HTTP_400_BAD_REQUEST)

    setattr(video, 'status', 'ON_STOP')
    video.save()
    machine = Machine.objects.get(pk=video.machine)
    value = 0
    if video.threads > 0:
        value = machine.in_use - video.threads
    else:
        value = machine.in_use
    Machine.objects.filter(pk=video.machine).update(
        in_use=value,
        is_full=False
    )
    InWork.objects.filter(video_id=video.pk).delete()

    return Response({"result": True}, status=status.HTTP_200_OK)


# on update
@extend_schema_view(
    post=extend_schema(
        description='Обновить конкретное видео',
        request=VideoOnUpdateSerializerSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_video(request):
    user = User.objects.get(username=request.user)
    video = VideoData.objects.get(pk=request.data['video_id'])

    if video.tag_for_search != request.data['main_tag']:
        setattr(video, 'tag_before', video.tag_for_search)
        setattr(video, 'tag_for_search', request.data['main_tag'])
    setattr(video, 'tags_array', request.data['tags_array'])
    # if video.threads != request.data['threads']:
    #     machine = Machine.objects.get(pk=video.machine)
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
        request=VideoDataSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_video(request):
    new_video = request.data
    user = User.objects.get(username=request.user)
    try:
        client_machine = ClientUser.objects.get(user=user).machine
        new_video['tag_for_search'] = new_video['main_tag']
        new_video['created_by'] = user.pk

        check = VideoData.objects.filter(video_url=new_video['video_url'])
        if len(check) != 0:
            return Response({"result": False, "msg": "Already exist"})

        serializer = VideoDataSerializer(data=new_video, many=False)
        serializer.is_valid(raise_exception=True)
        if serializer.client_create(client_machine.pk):
            return Response({"result": True}, status=status.HTTP_200_OK)
        else:
            return Response({"result": False, "msg": "Not enough free threads"})
    except:
        pass

    try:
        ClientUser.objects.get(user=user)
        return Response({"result": False, "msg": "Some error"})
    except:
        pass

    new_video['tag_for_search'] = new_video['main_tag']
    new_video['created_by'] = user.pk

    serializer = VideoDataSerializer(data=new_video, many=False)
    serializer.is_valid(raise_exception=True)

    if serializer.create():
        return Response({"result": True}, status=status.HTTP_200_OK)

    return Response({"result": False, "msg": "Not enough free threads"})


@extend_schema_view(
    post=extend_schema(
        description='Регистрация машины в системе',
        request=MachineSerializer,
        responses=AnswerMachineSerializer
    ),
)
@api_view(['POST'])
def add_machine(request):
    serializer = AnswerMachineSerializer(data=request.data, many=False)
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response({"result": True, "data": serializer.data}, status=status.HTTP_200_OK)


@extend_schema_view(
    get=extend_schema(
        description='Получить активные машины',
        responses=MachineSerializer(many=True)
    ),
)
@api_view(['GET'])
def get_all_machine(request):
    user = User.objects.get(username=request.user)
    try:
        client_machine = ClientUser.objects.get(user=user)
        queryset = Machine.objects.filter(client=user)
        serializer = MachineSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except:
        pass
    queryset = Machine.objects.filter(is_active=True, is_client_machine=False)
    serializer = MachineSerializer(queryset, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


# replace this to the admin view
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


# ---->


@extend_schema_view(
    get=extend_schema(
        description='Получение данных пользователя',
        responses=UserSerializerResponse
    ),
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_data(request):
    user = User.objects.get(username=request.user)

    # return Response({"res": user.pk}, status=status.HTTP_200_OK)
    queryset = UserProfile.objects.get(user=int(user.pk))
    serializer = UserSerializer(queryset, many=False)
    serializer = UserSerializerResponse({"result": True, "data": serializer.data}, many=False)
    return Response(serializer.data, status=status.HTTP_200_OK)


# replace this to the admin view
class FileUploadView(views.APIView):
    parser_classes = (MultiPartParser,)

    def post(self, request, format=None, id=None, ):
        if 'file' not in request.data:
            return Response({"result": False, "Error": "Empty content"})
        file = request.data['file']
        if str(file).endswith('.txt'):
            with open(file.name, 'wb+') as destination:
                for chunk in file.chunks():
                    destination.write(chunk)
            machine = ""
            with open(file.name, 'r') as destination:
                for line in destination:
                    if line.startswith('server'):
                        socket = line.split('=')[1]
                        machine = Machine.objects.filter(ip_address=socket.split(':')[0],
                                                         port=socket.split(':')[1]).first()

                        if 'action' in request.data:
                            if request.data['action'] == 'None':
                                Proxy.objects.filter(linked_to_machine=None).delete()
                                return Response({'result': True, 'msg': 'None machine proxy deleted'})
                            elif request.data['action'] == 're-setup':
                                Proxy.objects.filter(linked_to_machine=machine).delete()
                            else:
                                return Response({'result': False, 'msg': 'Action doesnt find'})
                    else:
                        Proxy.objects.create(
                            linked_to_machine=machine,
                            socket=line
                        )

            os.remove(str(file))
        return Response({"result": True}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def remove_proxy(request):
    data = request.data
    machine = Machine.objects.get(ip_address=data['machine_id']).pk
    Proxy.objects.filter(linked_to_machine=machine).delete()

    return Response({"result": True})


@api_view(['GET'])
def set_proxy_false(request):
    Proxy.objects.filter(in_use=True).update(
        in_use=False
    )
    return Response({"result": True})


# --->


@extend_schema_view(
    post=extend_schema(
        description='Включить/отключить продвижение через аккаунт',
        request=VideoDataIdSerializer,
        responses=ResultTrueForSwagger
    ),
)
@api_view(['POST'])
def set_account_to_video(request):
    video_pk = request.data['id']
    try:
        video = VideoData.objects.get(pk=video_pk)
        if video.acc_status == 'NEW':
            setattr(video, 'is_acc', False)
            setattr(video, 'acc_status', 'ON_STOP')
            video.save()
            return Response({"result": True}, status=status.HTTP_200_OK)

        setattr(video, 'is_acc', True)
        setattr(video, 'acc_status', 'NEW')
        video.save()
    except:
        return Response({"result": False, "msg": "No such video"})

    return Response({"result": True}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def set_video_filter(request, video_id):
    try:
        video = VideoData.objects.get(pk=video_id)
    except Exception as ex:
        return Response({"result": False, "data": {
            "video_id": video_id,
            "error": f'{ex}'
        }})
    filter_status = not video.search_by_filter

    try:
        filter_obj = FilterData.objects.get(video=video)
        setattr(filter_obj, 'update_by', request.user)
        setattr(filter_obj, 'is_active', filter_status)
        filter_obj.save()
    except:
        filter_obj = FilterData(
            video=video,
            is_active=filter_status,
            add_by=request.user
        )
        filter_obj.save()

    setattr(video, "search_by_filter", filter_status)
    setattr(video, "status", 'FILTER')
    video.save()

    return Response({"result": True, "data": {"video_id": video_id, "filter_status": filter_status}})


@api_view(["GET"])
def get_current_video_data(request, video_title):
    try:
        queryset = VideoData.objects.get(video_title=video_title)
        serializer = GetRequestVideoDataSerializer(queryset, many=False)
    except:
        return Response({"result": False, "msg": "No such video", "status": status.HTTP_200_OK})
    return Response({"result": True, "data": serializer.data, "status": status.HTTP_200_OK})


# client part
@extend_schema_view(
    post=extend_schema(
        description='Создать запрос в поддержку',
        request=ClientTicketSerializer,
        responses=ClientTicketResponse
    ),
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_ticket(request):
    data = request.data
    data['client'] = request.user.pk
    serializer = ClientTicketSerializer(data=data, many=False)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response({"result": True, "data": {"id": serializer.data['id'], "title": serializer.data['title'],
                                              "status": serializer.data['status']}})


@extend_schema_view(
    get=extend_schema(
        description='Получить все запросы',
        responses=ClientTicketSerializer
    ),
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_tickets(request):
    queryset = ClientTicket.objects.filter(client=request.user.pk).order_by("-updated_at")
    serializer = ClientTicketSerializer(queryset, many=True)

    return Response(serializer.data)
