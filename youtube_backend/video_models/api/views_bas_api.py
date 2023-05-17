# server part
import datetime

from django.db.models import Q
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from video_models.api.serializers import VideoDataSerializer, ErrorsFromBrowserAutomationStudioSerializer, \
    VideoTitlesSerializer, FilterVideoSerializer, VideoDataTitleSerializer
from video_models.models import VideoData, InWork, Proxy, Machine, BASFingerprint, FilterData


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def get_videos(request):
    machine_license = request.data
    machine = Machine.objects.get(machine_license=machine_license)
    queryset = VideoData.objects.filter(status='NEW',
                                        machine=machine.pk).first()
    serializer = VideoDataSerializer(queryset, many=False)
    serializer_array = [serializer.data]
    return Response(serializer_array, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def set_updated_video_data(request):
    for data in request.data['data']:
        try:
            InWork.objects.filter(video=data.split(':')[0]).delete()
        except:
            print('Already deleted')
    for data in request.data['data']:
        print(data)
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
        machine = Machine.objects.get(pk=video.machine)
        proxy = Proxy.objects.filter(is_active=True).first()
        if video.status not in ['END', 'ON_STOP']:
            setattr(video, 'status', 'IN_PROGRES')
            video.save()
            InWork.objects.create(
                machine=machine,
                proxy=proxy,
                video=video,
                thread_number=data.split(':')[9]
            )
    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def set_data_video_threads(request):
    for data in request.data['data']:
        print(data.split(':'))
        check_if_video_ex = InWork.objects.filter(video=VideoData.objects.get(pk=int(data.split(':')[0])),
                                                  thread_number=int(data.split(':')[9]))
        print("----")
        if len(check_if_video_ex) > 0:
            print(data.split(':')[1])
            continue
        if data.split(':')[0] == '0':
            continue
        print("----")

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
        if video.status not in ['END', 'ON_STOP']:
            setattr(video, 'status', 'IN_PROGRES')
            # machine = Machine.objects.get(pk=video.machine)
            proxy = Proxy.objects.filter(is_active=True).first()
            video.save()
            InWork.objects.create(
                machine=video.machine,
                video=video,
                proxy=proxy,
                thread_number=int(video_array['thread_number'])
            )
    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def increase_video_current_views(request):
    socket = request.data['socket'] + ' '
    video = VideoData.objects.get(pk=int(request.data['video_id'][0]))
    setattr(video, 'current_view', video.current_view + 1)
    video.save()
    Proxy.objects.filter(socket=socket).update(
        in_use=False
    )
    return Response(status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def check_view_goal_achieved(request):
    video = VideoData.objects.get(pk=int(request.data['video_id'][0]))
    if video.current_view >= video.views:
        InWork.objects.filter(pk=video.pk).delete()
        setattr(video, 'status', 'END')
        video.save()
        return Response({"result": True}, status=status.HTTP_200_OK)
    else:
        return Response({"result": False}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def on_error(request):
    answer = request.data
    answer['video'] = getattr(VideoData.objects.filter(video_title=request.data['video_id']).first(), 'pk')
    serializer = ErrorsFromBrowserAutomationStudioSerializer(data=answer, many=False)
    serializer.is_valid(raise_exception=True)
    serializer.find_one()
    socket = request.data['socket'] + ' '
    Proxy.objects.filter(socket=socket).update(
        in_use=False
    )
    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def get_updated_videos(request):
    machine_license = request.data
    machine = Machine.objects.get(machine_license=machine_license)
    video = VideoData.objects.filter(Q(status='UPDATED') | Q(status='ON_STOP'), machine=machine.pk)
    serializer = VideoDataSerializer(video, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def get_fingerprint(request):
    machine_license = request.data['license']
    machine = Machine.objects.get(machine_license=machine_license)
    machine_fingerprint = BASFingerprint.objects.get(machine=machine.pk).value
    return Response({"fingerprint": machine_fingerprint}, status=status.HTTP_200_OK)


@api_view(['POST'])
def get_rand_proxy(request):
    machine_license = request.data['socket']
    machine = Machine.objects.get(machine_license=machine_license)
    proxy = Proxy.objects.filter(in_use=False,
                                 linked_to_machine=machine.pk).order_by('?').first()
    if proxy is None:
        Proxy.objects.filter(in_use=True).update(
            in_use=False
        )
        proxy = Proxy.objects.filter(in_use=False,
                                     linked_to_machine=machine.pk).order_by('?').first()
    setattr(proxy, 'in_use', True)
    proxy.save()
    return Response({"socket": proxy.socket})


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def current_threads_on_machine(request):
    machine_license = request.data['license']
    current_threads_in_bas = request.data['threads']
    machine = Machine.objects.get(machine_license=machine_license)
    setattr(machine, 'in_use_bas', current_threads_in_bas)
    machine.save()

    return Response({"result": True}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['GET'])
def check_active_video(request, machine_license):
    machine = Machine.objects.get(machine_license=machine_license)
    videos = VideoData.objects.filter(machine=machine.pk, status='IN_PROGRES')
    video_ids = []
    for video in videos:
        video_ids.append({"tag_for_search": video.video_title})

    serializer = VideoTitlesSerializer(videos, many=True)

    return Response({"result": True, "data": serializer.data}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['GET'])
def check_no_active_video(request, machine_license):
    machine = Machine.objects.get(machine_license=machine_license)
    videos = VideoData.objects.filter(~Q(status='IN_PROGRES'), ~Q(status='UPDATED'), ~Q(status='NEW'),
                                      machine=machine.pk)
    video_ids = []
    for video in videos:
        video_ids.append({"tag": video.video_title})

    serializer = VideoTitlesSerializer(video_ids, many=True)

    return Response({"result": True, "data": serializer.data}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['GET'])
def get_acc_video(request, machine_license):
    try:
        machine = Machine.objects.get(machine_license=machine_license)
    except:
        return Response({"result": False, "msg": "Wrong machine"}, status=status.HTTP_404_NOT_FOUND)

    queryset = VideoData.objects.filter(acc_status='NEW', is_acc=True).first()
    serializer = VideoDataSerializer(queryset, many=False)
    try:
        setattr(queryset, 'acc_status', 'IN_PROGRES')
        queryset.save()
    except:
        return Response({"result": False, "mag": "No acc video"}, status=status.HTTP_200_OK)

    return Response([serializer.data], status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def up_acc_view(request, machine_license):
    try:
        machine = Machine.objects.get(machine_license=machine_license)
        video = VideoData.objects.get(video_title=request.data['tag'])
    except:
        return Response({"result": False, "msg": "Wrong machine"}, status=status.HTTP_404_NOT_FOUND)
    video_tag = request.data['tag']
    views = video.use_acc + 1
    sts = "OK"
    if views >= machine.acc_on_machine:
        VideoData.objects.filter(video_title=video_tag).update(
            use_acc=views,
            acc_status='END'
        )
        sts = 'END'
    else:
        VideoData.objects.filter(video_title=video_tag).update(
            use_acc=views
        )

    return Response({"result": True, 'status': sts}, status=status.HTTP_200_OK)


@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['GET'])
def get_machine_command_status(request, machine_license):
    try:
        machine = Machine.objects.get(machine_license=machine_license)
    except:
        return Response({"result": False, "msg": "Wrong machine"}, status=status.HTTP_404_NOT_FOUND)
    if machine.command_status == 'SERVICE':
        setattr(machine, 'command_status', 'WORK')
        machine.save()
        return Response({"result": True, 'status': 'CLEAR_ALL_THREADS'}, status=status.HTTP_200_OK)

    return Response({"result": True, 'status': 'WORK'}, status=status.HTTP_200_OK)


@api_view(["GET"])
def get_fileter_videos(request, machine_license):
    try:
        machine = Machine.objects.get(machine_license=machine_license)
    except:
        return Response({"result": False, "msg": "Wrong machine"}, status=status.HTTP_404_NOT_FOUND)
    queryset = VideoData.objects.filter(status='FILTER', machine=machine)
    print(queryset)
    serializer = FilterVideoSerializer(queryset, many=True)
    if len(serializer.data):
        VideoData.objects.filter(status='FILTER',
                                 machine=machine).update(
            status='IN_PROGRES'
        )
        return Response({"result": True, 'data': serializer.data}, status=status.HTTP_200_OK)

    return Response({"result": False}, status=status.HTTP_200_OK)


@api_view(["GET"])
def stop_filter(request, machine_license):
    try:
        machine = Machine.objects.get(machine_license=machine_license)
    except:
        return Response({"result": False, "msg": "Wrong machine"}, status=status.HTTP_404_NOT_FOUND)
    videos_to_filter = VideoData.objects.filter(machine=machine, search_by_filter=True)
    video_arr = []
    print(videos_to_filter)
    for video in videos_to_filter:
        try:
            queryset = FilterData.objects.get(video=video, is_active=True)
            time_start = queryset.time_start.hour
            if datetime.datetime.now().hour < 12:
                current_time = datetime.datetime.now().hour + 24
            else:
                current_time = datetime.datetime.now().hour
            dif = current_time - time_start
            if dif >= 12:
                setattr(queryset, "is_active", False)
                setattr(queryset, "time_end", datetime.datetime.now().time())
                setattr(video, "search_by_filter", False)
                video.save()
                queryset.save()
                video_arr.append(video.video_title)
        except:
            pass
    if len(video_arr) > 0:
        return Response({"result": True, "ids": video_arr}, status=status.HTTP_200_OK)

    return Response({"result": False}, status=status.HTTP_200_OK)
