from django.db.models import Q
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .serializers import VideoDataSerializer, InWorkSerializer, GetRequestVideoDataSerializer
from ..models import VideoData, InWork, Machine, Proxy


# server part
@api_view(['POST'])
def get_videos(request):
    print(request.data)
    machine_id = request.data
    print(machine_id)
    queryset = VideoData.objects.filter(status='NEW', machine=machine_id)
    serializer = VideoDataSerializer(queryset, many=True)
    print(serializer.data)
    return Response(serializer.data, status=status.HTTP_200_OK)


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
        machine = Machine.objects.filter(is_active=True).first()
        proxy = Proxy.objects.filter(is_active=True).first()
        setattr(video, 'status', 'IN_PROGRES')
        video.save()
        InWork.objects.create(
            machine=machine,
            proxy=proxy,
            video=video,
            thread_number=int(video_array['thread_number'])
        )
    return Response({"result": True}, status=status.HTTP_200_OK)


@api_view(['POST'])
def set_data_video_threads(request):
    for data in request.data['data']:
        print(data.split(':')[0], type(data.split(':')[0]))
        check_if_video_ex = InWork.objects.filter(video=VideoData.objects.get(pk=int(data.split(':')[0])),
                                                  thread_number=int(data.split(':')[9]))
        if len(check_if_video_ex) > 0:
            continue
        if data.split(':')[0] == '0':
            continue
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
        print(video_array)
        video = VideoData.objects.get(pk=int(video_array['id']))
        setattr(video, 'status', 'IN_PROGRES')
        machine = Machine.objects.filter(is_active=True).first()
        proxy = Proxy.objects.filter(is_active=True).first()
        video.save()
        InWork.objects.create(
            machine=machine,
            video=video,
            proxy=proxy,
            thread_number=int(video_array['thread_number'])
        )
    return Response({"result": True}, status=status.HTTP_200_OK)


@api_view(['POST'])
def increase_video_current_views(request):
    video = VideoData.objects.get(pk=int(request.data['video_id'][0]))
    setattr(video, 'current_view', video.current_view + 1)
    video.save()

    return Response(status=status.HTTP_200_OK)


@api_view(['POST'])
def check_view_goal_achieved(request):
    video = VideoData.objects.get(pk=int(request.data['video_id'][0]))
    if video.current_view >= video.views:
        InWork.objects.filter(pk=video.pk).delete()
        return Response({"result": True}, status=status.HTTP_200_OK)
    else:
        return Response({"result": False}, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_updated_videos(request):
    video = VideoData.objects.filter(Q(status='UPDATED') | Q(status='ON_STOP'))
    serializer = VideoDataSerializer(video, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def bas_after_update(request):
    return Response(status=status.HTTP_200_OK)


# client part
@api_view(['GET'])
def get_all_video(request):
    all_video = VideoData.objects.all()
    serializer = GetRequestVideoDataSerializer(all_video, many=True)
    return Response({"result": serializer.data}, status=status.HTTP_200_OK)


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


@api_view(['POST'])
def add_video(request):
    new_video = request.data
    print(new_video['threads'])
    machine = Machine.objects.filter(is_full=False, is_active=True).order_by('in_use')
    for item in machine:
        if new_video['threads'] < item.max_threads and item.in_use + new_video['threads'] <= item.max_threads:
            VideoData.objects.create(
                video_title=new_video['video_title'],
                video_url=new_video['video_url'],
                tag_for_search=new_video['main_tag'],
                tags_array=new_video['tags_array'],
                views=new_video['views'],
                threads=new_video['threads'],
                comment=new_video['comment'],
                machine=item
            )
            max_threads = item.max_threads
            if item.max_threads - 1 == item.in_use + new_video['threads']:
                is_full = True
            else:
                is_full = False
            Machine.objects.filter(pk=item.pk).update(
                in_use=item.in_use + new_video['threads'],
                is_full=is_full
            )

        return Response({"result": True}, status=status.HTTP_200_OK)

    return Response({"result": False, "msg": "Not enough free threads"})
