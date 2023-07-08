import time

from asgiref.sync import async_to_sync
from django.conf import settings
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import transaction
from django.utils import timezone
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import requests
from video_models.api import serializers
from video_models import models
import datetime
from django.db.models import Q
from aiogram import Bot, Dispatcher

bot = Bot(token=settings.BOT_TOKEN)
dp = Dispatcher(bot)
chat_id = settings.CHAT_ID


@async_to_sync
async def send_notification(data, notification_type=None):

    if notification_type == "ERROR":
        data = f'Видео: {data["youtube_id"]}\n Тэг: {data["video_tag"]}\n Сервер: {data["server"]}, Завершилось с ошибкой: {data["error_msg"]}'
    await bot.send_message(chat_id, data)


def check_is_payday():
    machines = models.Machine.objects.filter(is_triggered=False)
    bas_fingerprints = models.BASFingerprint.objects.filter(is_triggered=False)
    pay_machines = ""
    pay_fingerprint = ""
    today = timezone.now()
    check_value = datetime.timedelta(days=2)
    if machines:
        for machine in machines:
            print("machine.pay_date", machine.pay_date)
            if check_value > machine.pay_date - today:
                pay_machines += f'Сервер: {machine.pk}\nСообщение: Ожидает оплаты\nВладелец: {machine.owner}\n\n'
                setattr(machine, "is_triggered", True)
                machine.save()
    if bas_fingerprints:
        for fingerprint in bas_fingerprints:
            if check_value > fingerprint.pay_date - today:
                pay_fingerprint += f'Фингер: {fingerprint.value}\nСообщение: Ожидает оплаты\nВладелец: {machine.owner}\n\n'
                setattr(fingerprint, "is_triggered", True)
                fingerprint.save()

    if pay_machines or pay_fingerprint:
        data = f'Сервера:\n'+pay_machines + '\n\n\n' + f'Фингеры:\n'+pay_fingerprint
        send_notification(data)


def update_video_data():
    machines = models.Machine.objects.filter(is_active=True)
    if machines:
        for machine in machines:
            data_log = None

            try:
                data_log = models.LogData.objects.get(machine=machine)
                time_check = data_log.last_log.hour + 3
                current_time = datetime.datetime.now().hour
                if time_check - current_time == 0 or time_check - current_time == 1:
                    return True
            except Exception as ex:
                print(ex)

            url = f'http://{machine.pk}/api/v1/get_videos/'
            try:
                answer = requests.get(url).json()
            except Exception as ex:
                answer = None
                setattr(machine, 'is_active', False)
                machine.save()

            url = f'http://{machine.pk}/api/v1/get_errors/'
            try:
                error_answer = requests.get(url).json()
                if error_answer.get('data'):
                    for error in error_answer['data']:

                        try:
                            check_error = models.ErrorsFromBrowserAutomationStudio.objects.filter(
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
                                    new_error = models.ErrorsFromBrowserAutomationStudio(
                                        machine=machine,
                                        video_id=error['video_site_id'],
                                        error_type=error['error_type'],
                                        error_text=error['error_text'],
                                        number_of_errors=error['number_of_errors']
                                    )
                                    new_error.save()
                                except:
                                    new_error = models.ErrorsFromBrowserAutomationStudio(
                                        machine=machine,
                                        video_id=error['video_site_id'],
                                        error_text=error['error_text'],
                                        error_type='UNKNOWN_ERROR',
                                        number_of_errors=error['number_of_errors']
                                    )
                                    new_error.save()
                        except:
                            try:
                                check_error = models.ErrorsFromBrowserAutomationStudio.objects.filter(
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
                                    new_error = models.ErrorsFromBrowserAutomationStudio(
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
                setattr(machine, 'is_active', False)
                machine.save()

            if answer.get('data'):
                models.Machine.objects.filter(pk=machine.pk).update(
                    in_use=answer['count'],
                    is_full=True if answer['count'] >= machine.max_threads else False
                )
                for video in answer['data']:
                    models.VideoData.objects.filter(
                        pk=video['id']
                    ).update(
                        current_view=video['views']
                    )
                if not data_log:
                    models.LogData.objects.create(
                        machine=machine
                    )
                else:
                    setattr(data_log, 'last_log', datetime.datetime.now().time())
                    data_log.save()

    return True


# new_video
def filter_pagination_video(limit: int, offset: int, data=None):
    qs = models.VideoData.objects.filter(**data).order_by('-id')

    paginator = Paginator(qs, limit)
    qs = qs[offset:offset+limit]
    body = {
        "num_pages": paginator.num_pages,
        "data": serializers.GetRequestVideoDataSerializer(qs, many=True).data
    }
    check_is_payday()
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
    check_is_payday()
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
    update_video_data()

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
    check_is_payday()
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
    update_video_data()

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
    check_is_payday()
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
    update_video_data()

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
    check_is_payday()
    return Response(response, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='Добавление нового видео',
        request=serializers.VideoDataSerializer,
        responses=serializers.ResultTrueForSwagger
    ),
)
@transaction.atomic
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_video(request):
    new_video = request.data
    user = User.objects.get(username=request.user)
    try:
        client_machine = models.ClientUser.objects.get(user=user).machine
        new_video['tag_for_search'] = new_video['main_tag']
        new_video['created_by'] = user.pk

        serializer = serializers.VideoDataSerializer(data=new_video, many=False)
        serializer.is_valid(raise_exception=True)

        new_video = serializer.client_create(client_machine.pk)

        if new_video:
            url = f'http://{new_video.machine.pk}/api/v1/add_videos/'
            send_data = {
                "video_title": new_video.video_title,
                "site_id": new_video.pk,
                "tag_for_search": new_video.tag_for_search,
                "count_threads": request.data['threads'],
                "views": new_video.views,
                "tags_array": new_video.tags_array,
                "search_by_filter": new_video.search_by_filter
            }
            try:
                answer = requests.post(url, json=send_data).json()
            except Exception as ex:
                setattr(new_video.machine, "is_active", False)
                new_video.machine.save()
                return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

            if not answer.get('result'):
                models.VideoData.objects.get(pk=send_data['site_id']).delete()
                setattr(new_video.machine, "in_use", answer.get('count'))
                setattr(new_video.machine, "is_full", True if answer.get('count') >= new_video.machine.max_threads else False)
                new_video.machine.save()
                return Response({"result": False, "msg": "Видео не было добавлено"})
            setattr(new_video, 'status', 'IN_PROGRES')
            new_video.save()
            return Response({"result": True}, status=status.HTTP_200_OK)

        else:
            return Response({"result": False, "msg": "Не достаточно свобного места"})
    except Exception as ex:
        print(ex)

    new_video['tag_for_search'] = new_video['main_tag']
    new_video['created_by'] = user.pk

    serializer = serializers.VideoDataSerializer(data=new_video, many=False)
    serializer.is_valid(raise_exception=True)

    new_video = serializer.create()
    if new_video:
        url = f'http://{new_video.machine.pk}/api/v1/add_videos/'
        send_data = {
            "video_title": new_video.video_title,
            "site_id": new_video.pk,
            "tag_for_search": new_video.tag_for_search,
            "count_threads": new_video.threads,
            "views": new_video.views,
            "tags_array": new_video.tags_array,
            "search_by_filter": new_video.search_by_filter
        }
        try:
            answer = requests.post(url, json=send_data).json()
        except Exception as ex:
            setattr(new_video.machine, 'is_active', False)
            new_video.machine.save()
            return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

        if not answer.get('result'):
            models.VideoData.objects.get(pk=send_data['site_id']).delete()
            setattr(new_video.machine, "in_use", answer.get('count'))
            setattr(new_video.machine, 'is_full',
                    True if answer.get('count') >= new_video.machine.max_threads else False)
            setattr(new_video.machine, "is_full", True)
            new_video.machine.save()
            return Response({"result": False, "msg": "Видео не было добавлено"})

        setattr(new_video, 'status', 'IN_PROGRES')
        new_video.save()
        return Response({"result": True}, status=status.HTTP_200_OK)
    check_is_payday()
    return Response({"result": False, "msg": "Не достаточно свобного места"})


# НАДО УБРАТЬ К ХУЯМ ЭТО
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
    check_is_payday()
    return Response({"result": serializer.data}, status=status.HTTP_200_OK)
# НАДО УБРАТЬ К ХУЯМ ЭТО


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
        return Response({"result": False, "msg": "Видео не существует.", "error": f'{ex}'},
                        status=status.HTTP_400_BAD_REQUEST)

    if video.acc_machine and video.acc_status == "NEW":
        print("__here__")
        time.sleep(0.500)
        print("__here__")

        url = f'http://{video.acc_machine.pk}/api/v1/stop_video/'
        try:
            answer = requests.post(url, json={"id": video.pk}).json()
        except Exception as ex:
            setattr(video.acc_machine, 'is_active', False)
            video.acc_machine.save()
            return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}', "data": {"id": video.pk, "url": url}})

        # if not answer.get('result'):
        #     return Response({"result": False, "msg": "Видео не было остановлено или уже остановленно."},
        #                     status=status.HTTP_200_OK)

    url = f'http://{video.machine.pk}/api/v1/stop_video/'
    try:
        answer = requests.post(url, json={"id": video.pk}).json()
    except Exception as ex:
        setattr(video.machine,'is_active', False)
        video.machine.save()
        return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

    if not answer.get('result'):
        return Response({"result": False, "msg": "Видео не было остановлено или уже остановленно."}, status=status.HTTP_200_OK)

    setattr(video, 'status', 'ON_STOP')
    video.save()
    setattr(video.machine, 'in_use', answer.get('count'))
    setattr(video.machine, 'is_full', True if answer['count'] >= video.machine.max_threads else False)
    video.machine.save()
    check_is_payday()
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
    user = request.user
    video = models.VideoData.objects.get(pk=request.data['video_id'])

    if video.tag_for_search != request.data['main_tag']:
        setattr(video, 'tag_before', video.tag_for_search)
        setattr(video, 'tag_for_search', request.data['main_tag'])
        if video.acc_status == 'IN_PROGRES':
            setattr(video, 'acc_status', 'UPDATED')
    setattr(video, 'tags_array', request.data['tags_array'] if request.data.get('tags_array') else video.tags_array)
    if video.threads != request.data['threads']:
        if video.machine.max_threads >= request.data['threads'] + video.machine.in_use - video.threads:
            setattr(video.machine, 'in_use', request.data['threads'] + video.machine.in_use - video.threads)
            setattr(video, 'threads', request.data['threads'])
        else:
            return Response({"result": False, "mag": "Слишком много установленно потоков"}, status=status.HTTP_200_OK)

    if video.acc_machine and video.acc_status == "NEW":
        print("__here__")
        time.sleep(0.500)
        print("__here__")
        url = f'http://{video.acc_machine.pk}/api/v1/update_records/'
        try:
            data = request.data
            data['threads'] = 2
            answer = requests.post(url, json=data).json()
        except Exception as ex:
            setattr(video.acc_machine, 'is_active', False)
            video.acc_machine.save()
            return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})
        if not answer.get("result"):
            setattr(video.acc_machine, 'in_use', answer['count'])
            setattr(video.acc_machine, 'is_full', True if answer['count'] >= video.acc_machine.max_threads else False)
            video.acc_machine.save()
            return Response({"result": False, "mag": "Слишком много установленно потоков"}, status=status.HTTP_200_OK)

    url = f'http://{video.machine.pk}/api/v1/update_records/'
    try:
        data = request.data
        data['threads'] = request.data['threads']
        answer = requests.post(url, json=request.data).json()
    except Exception as ex:
        setattr(video.machine, 'is_active', False)
        video.machine.save()
        return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})
    if not answer.get("result"):
        setattr(video.machine, 'in_use', answer['count'])
        setattr(video.machine, 'is_full', True if answer['count'] >= video.machine.max_threads else False)
        video.machine.save()
        return Response({"result": False, "mag": "Слишком много установленно потоков"}, status=status.HTTP_200_OK)

    setattr(video.machine, "in_use", answer.get('count'))
    video.machine.save()

    setattr(video, 'comment', request.data['comment'] if request.data.get('comment') else video.comment)
    setattr(video, 'updated_by', user)
    video.save()
    check_is_payday()
    return Response({"result": True}, status=status.HTTP_200_OK)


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
    queryset = models.Machine.objects.filter(is_active=True, is_acc_machine=False, is_client_machine=False)
    serializer = serializers.MachineSerializer(queryset, many=True)
    check_is_payday()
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
    check_is_payday()
    return Response(serializer.data, status=status.HTTP_200_OK)


# Придумать реалзацию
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
    print("__here__")
    time.sleep(0.500)
    print("__here__")
    try:
        video = models.VideoData.objects.get(pk=video_pk)

        if video.acc_status == 'NEW':
            url = f'http://{video.acc_machine.pk}/api/v1/stop_video/'
            try:
                answer = requests.post(url, json={"id": video.pk}).json()
                setattr(video.acc_machine, "in_use", video.acc_machine.in_use - 2)
                video.acc_machine.save()
            except Exception as ex:
                setattr(video.acc_machine, 'is_active', False)
                video.acc_machine.save()
                return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

            if not answer.get('result'):
                return Response({"result": False, "msg": "Видео не было остановлено или уже остановленно."},
                                status=status.HTTP_200_OK)
            setattr(video, 'is_acc', False)
            setattr(video, 'acc_status', 'ON_STOP')
            video.save()
            return Response({"result": True}, status=status.HTTP_200_OK)

        if not video.acc_machine:
            acc_machines = models.Machine.objects.filter(is_active=True, is_acc_machine=True,
                                                         is_full=False).order_by('in_use')
            _machine_acc = False
            for machine in acc_machines:
                if machine.in_use <= machine.max_threads - 2:
                    _machine_acc = machine
                    break
            if _machine_acc:
                setattr(video, 'acc_machine', _machine_acc)
                url = f'http://{_machine_acc.pk}/api/v1/add_videos/'
                send_data = {
                    "video_title": video.video_title,
                    "site_id": video.pk,
                    "tag_for_search": video.tag_for_search,
                    "count_threads": 2,
                    "views": video.views,
                    "tags_array": video.tags_array,
                    "search_by_filter": video.search_by_filter
                }

                try:
                    answer = requests.post(url, json=send_data).json()
                    setattr(_machine_acc, "in_use", _machine_acc.in_use+2)
                    _machine_acc.save()
                except Exception as ex:
                    setattr(_machine_acc, "is_active", False)
                    _machine_acc.save()
                    return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

                if not answer.get('result'):
                    setattr(_machine_acc, "in_use", answer.get('count'))
                    setattr(_machine_acc, "is_full", True if answer.get('count') >= _machine_acc.max_threads else False)
                    _machine_acc.save()
                    return Response({"result": False, "msg": "Видео не было добавлено"})

            else:
                return Response({"result": False, "msg": "На машинах нет места под аккаунты", "check": _machine_acc})

        setattr(video, 'is_acc', True)
        setattr(video, 'acc_status', 'NEW')
        video.save()
    except Exception as ex:
        return Response({"result": False, "msg": "Видео не существует", "error": f'{ex}'},
                        status=status.HTTP_400_BAD_REQUEST)
    check_is_payday()
    return Response({"result": True}, status=status.HTTP_200_OK)
# Придумать реалзацию


@api_view(['GET'])
def stop_video_filter(request, video_id):
    try:
        video = models.VideoData.objects.get(pk=video_id)
    except Exception as ex:
        print(ex)
        return Response({"result": False})
    setattr(video, 'search_by_filter', False)
    try:
        filter_obj = models.FilterData.objects.get(video=video)
        setattr(filter_obj, 'is_active', False)
        setattr(video, 'status', 'IN_PROGRES')
        filter_obj.save()
    except Exception as ex:
        print(ex)
    video.save()
    check_is_payday()
    return Response({"result": True})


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

    if filter_status:

        if video.acc_machine and video.acc_status == 'NEW':
            print("__here__")
            time.sleep(0.500)
            print("__here__")
            url = f'http://{video.acc_machine.pk}/api/v1/set_filter/{video.pk}/'
            try:
                answer = requests.get(url).json()
            except Exception as ex:
                setattr(video.acc_machine, 'is_active', False)
                video.acc_machine.machine.save()
                return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

        url = f'http://{video.machine.pk}/api/v1/set_filter/{video.pk}/'
        try:
            answer = requests.get(url).json()
        except Exception as ex:
            setattr(video.machine, 'is_active', False)
            video.machine.save()
            return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})
        setattr(video, "acc_status", 'FILTER')
    video.save()
    check_is_payday()
    return Response({"result": True, "data": {"video_id": video_id, "filter_status": filter_status}})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def transfer_or_restart_video(request, video_id):
    try:
        models.ClientUser.objects.get(user=request.user).machine_id
    except Exception as ex:
        print(ex)
        return Response({"result": False, "mag": "Доступ не предоставлен"})
    try:
        video = models.VideoData.objects.get(pk=video_id)
    except Exception as ex:
        print(ex)
        return Response({"result": False, "mag": "Видео не существует"})
    if video.status in ['ON_STOP', 'END']:
        machines = models.Machine.objects.filter(is_active=True, is_full=False, is_acc_machine=False,
                                                 is_client_machine=False)
        if not machines:
            return Response({"result": False, "msg": "Нет свободного места."})

        for machine in machines:
            check_place = machine.in_use + video.threads
            if machine.max_threads >= check_place:
                url = f'http://{machine.pk}/api/v1/add_videos/'
                send_data = {
                    "video_title": video.video_title,
                    "site_id": video.pk,
                    "tag_for_search": video.tag_for_search,
                    "count_threads": video.threads,
                    "views": video.views,
                    "tags_array": video.tags_array,
                    "search_by_filter": video.search_by_filter
                }
                try:
                    answer = requests.post(url, json=send_data).json()
                except Exception as ex:
                    setattr(machine, 'is_active', False)
                    machine.save()
                    return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

                if not answer.get('result'):
                    setattr(machine, "in_use", answer.get('count'))
                    setattr(machine, "is_full", True if answer.get('count') >= machine.max_threads else False)
                    machine.save()
                    return Response({"result": False, "msg": "Видео не было добавлено"})
                else:
                    setattr(video, 'machine', machine)
                    setattr(machine, 'in_use', check_place)
                    setattr(machine, "is_full", True if check_place >= machine.max_threads else False)
                    setattr(video, 'status', 'IN_PROGRES')
                    machine.save()
                    video.save()
                    return Response({"result": True, "machine": machine.pk})

    if video.status in ['NEW', 'IN_PROGRES']:
        machines = models.Machine.objects.filter(~Q(pk=video.machine.pk), is_active=True, is_full=False,
                                                 is_acc_machine=False,
                                                 is_client_machine=False)
        if not machines:
            return Response({"result": False, "msg": "Нет свободного места."})

        for machine in machines:
            check_place = machine.in_use + video.threads
            if machine.max_threads >= check_place:
                print("__here__")
                time.sleep(0.500)
                print("__here__")
                url = f'http://{machine.pk}/api/v1/add_videos/'
                send_data = {
                    "video_title": video.video_title,
                    "site_id": video.pk,
                    "tag_for_search": video.tag_for_search,
                    "count_threads": video.threads,
                    "views": video.views,
                    "tags_array": video.tags_array,
                    "search_by_filter": video.search_by_filter
                }
                try:
                    answer = requests.post(url, json=send_data).json()
                except Exception as ex:
                    setattr(machine, 'is_active', False)
                    machine.save()
                    return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

                if not answer.get('result'):
                    setattr(machine, "in_use", answer.get('count'))
                    setattr(machine, "is_full", True if answer.get('count') >= machine.max_threads else False)
                    machine.save()
                    return Response({"result": False, "msg": "Видео не было добавлено"})
                else:

                    setattr(machine, 'in_use', check_place)
                    setattr(machine, "is_full", True if check_place >= machine.max_threads else False)

                    url = f'http://{video.machine.pk}/api/v1/stop_video/'
                    try:
                        answer = requests.post(url, json={"id": video.pk}).json()
                    except Exception as ex:
                        setattr(video.machine, 'is_active', False)
                        video.machine.save()
                        return Response({"result": False, "msg": "Нет связи с сервером", "error": f'{ex}'})

                    if not answer.get('result'):
                        return Response(
                            {"result": False, "msg": "Видео не было остановлено или уже остановленно."},
                            status=status.HTTP_200_OK)
                    setattr(video, 'machine', machine)
                    machine.save()
                    video.save()
                    check_is_payday()
                    return Response({"result": True, "machine": machine.pk})

    return Response({"result": False, "msg": "Данное видео не возможно перенести/перезапустить."})


@api_view(['POST'])
def trigger_error_notification(request):
    send_notification(request.data, 'ERROR')
    return Response({"result": True})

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
