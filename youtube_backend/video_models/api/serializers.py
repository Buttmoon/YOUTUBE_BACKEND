import calendar
import datetime

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from ..models import VideoData, InWork, Machine, ErrorsFromBrowserAutomationStudio, BASFingerprint, UserProfile, \
    ClientTicket


class VideoDataSerializer(serializers.ModelSerializer):
    @transaction.atomic
    def client_create(self, machine_pk):
        machine = Machine.objects.get(pk=machine_pk)
        data = self.validated_data
        if data['threads'] < machine.max_threads and machine.in_use + data['threads'] <= machine.max_threads:
            check_value = machine.in_use + data['threads']
            if machine.max_threads - 1 == check_value:
                VideoData.objects.create(
                    video_title=data['video_title'],
                    video_url=data['video_url'],
                    tag_for_search=data['tag_for_search'],
                    tags_array=data['tags_array'],
                    views=data['views'],
                    threads=data['threads'],
                    comment=data['comment'],
                    machine=machine,
                    created_by=data['created_by'],
                    video_on_client_machine=True
                )
                Machine.objects.filter(pk=machine.pk).update(
                    in_use=check_value,
                    is_full=True
                )

                return True
            elif machine.max_threads - 1 > check_value:
                VideoData.objects.create(
                    video_title=data['video_title'],
                    video_url=data['video_url'],
                    tag_for_search=data['tag_for_search'],
                    tags_array=data['tags_array'],
                    views=data['views'],
                    threads=data['threads'],
                    comment=data['comment'],
                    machine=machine,
                    created_by=data['created_by'],
                    video_on_client_machine=True
                )
                Machine.objects.filter(pk=machine.pk).update(
                    in_use=check_value,
                )
                return True
            elif machine.max_threads < check_value:
                return False

        return False

    @transaction.atomic
    def create(self):
        machine = Machine.objects.filter(is_full=False, is_active=True, is_client_machine=False).order_by('-in_use')
        data = self.validated_data
        for item in machine:
            check_value = item.in_use + data['threads']
            if data['threads'] < item.max_threads and check_value <= item.max_threads:
                if check_value < item.max_threads-1:
                    VideoData.objects.create(
                        video_title=data['video_title'],
                        video_url=data['video_url'],
                        tag_for_search=data['tag_for_search'],
                        tags_array=data['tags_array'],
                        views=data['views'],
                        threads=data['threads'],
                        comment=data['comment'],
                        machine=item,
                        created_by=data['created_by']
                    )
                    Machine.objects.filter(pk=item.pk).update(
                        in_use=item.in_use + data['threads'],
                        is_full=False
                    )
                    return True
                elif item.max_threads-1 == check_value:
                    VideoData.objects.create(
                        video_title=data['video_title'],
                        video_url=data['video_url'],
                        tag_for_search=data['tag_for_search'],
                        tags_array=data['tags_array'],
                        views=data['views'],
                        threads=data['threads'],
                        comment=data['comment'],
                        machine=item,
                        created_by=data['created_by']
                    )
                    Machine.objects.filter(pk=item.pk).update(
                        in_use=item.in_use + data['threads'],
                        is_full=True
                    )
                    return True
        return False

    class Meta:
        model = VideoData
        fields = "__all__"


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['pk', 'user_role', 'first_name', 'last_name']


class UserSerializerResponse(serializers.Serializer):
    result = serializers.BooleanField()
    data = UserSerializer(many=False)


class CountOfViewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoData
        fields = ["current_view"]


class InWorkSerializer(serializers.ModelSerializer):
    machine = serializers.CharField(source='machine.ip_address')
    proxy = serializers.CharField(source='proxy.socket', allow_null=True)

    class Meta:
        model = InWork
        fields = ["id", "machine", "proxy", "thread_number", "created_at"]


class ErrorsFromBASSerializer(serializers.ModelSerializer):
    class Meta:
        model = ErrorsFromBrowserAutomationStudio
        fields = ['error_type', 'error_text', 'number_of_errors', 'updated_at']


class GetRequestVideoDataSerializer(serializers.ModelSerializer):
    video_at_work = InWorkSerializer(many=True, read_only=True)
    error_to_video = ErrorsFromBASSerializer(many=True, read_only=True, allow_null=True)

    class Meta:
        model = VideoData
        fields = '__all__'


class ErrorsFromBrowserAutomationStudioSerializer(serializers.ModelSerializer):
    def find_one(self):
        data = self.validated_data

        try:
            check_error = ErrorsFromBrowserAutomationStudio.objects.filter(
                machine=data['machine'],
                video=data['video'],
                error_type=data['error_type'],
                error_text=data['error_text'],
            ).first()
            if check_error:
                curr_count = check_error.number_of_errors
                setattr(check_error, 'number_of_errors', curr_count + 1)
                setattr(check_error, 'updated_at', timezone.now())
                check_error.save()

            else:
                try:
                    new_error = ErrorsFromBrowserAutomationStudio(
                        machine=data['machine'],
                        video=data['video'],
                        error_type=data['error_type'],
                        error_text=data['error_text']
                    )
                    new_error.save()
                except:
                    new_error = ErrorsFromBrowserAutomationStudio(
                        machine=data['machine'],
                        video=data['video'],
                        error_type='UNKNOWN_ERROR',
                        error_text=data['error_text']
                    )
                    new_error.save()
        except:
            try:
                check_error = ErrorsFromBrowserAutomationStudio.objects.filter(
                    machine=data['machine'],
                    video=data['video'],
                    error_type='UNKNOWN_ERROR',
                    error_text=data['error_text'],
                ).first()
                if check_error:
                    curr_count = check_error.number_of_errors
                    setattr(check_error, 'number_of_errors', curr_count + 1)
                    setattr(check_error, 'updated_at', timezone.now())
                    check_error.save()
                else:
                    new_error = ErrorsFromBrowserAutomationStudio(
                        machine=data['machine'],
                        video=data['video'],
                        error_type='UNKNOWN_ERROR',
                        error_text=data['error_text']
                    )
                    new_error.save()
            except:
                return False
            return True

        return True

    class Meta:
        model = ErrorsFromBrowserAutomationStudio
        fields = '__all__'


class ResultTrueForSwagger(serializers.Serializer):
    result = serializers.BooleanField()


class VideoIdSerializerSerializer(serializers.Serializer):
    video_id = serializers.IntegerField()


VIDEO_STATUS = (
    ("NEW", "NEW"),
    ("IN_PROCESSING", "IN_PROCESSING"),
    ("IN_PROGRES", "IN_PROGRES"),
    ("END", "END"),
    ("UPDATED", "UPDATED"),
    ("ON_STOP", "ON_STOP"),
)


class VideoOnUpdateSerializerSerializer(serializers.Serializer):
    video_id = serializers.IntegerField()
    main_tag = serializers.CharField()
    tags_array = serializers.CharField()
    threads = serializers.IntegerField()
    status = serializers.ChoiceField(choices=VIDEO_STATUS)
    comment = serializers.CharField()


class MachineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Machine
        fields = ['ip_address', 'pay_date', "max_threads", "in_use", "in_use_bas"]


class AnswerMachineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Machine
        fields = ['ip_address', 'pay_date', 'machine_license', "max_threads"]


class AddMachineSerializer(serializers.Serializer):
    result = serializers.BooleanField(
        default=True
    )
    license = serializers.UUIDField()
    max_threads = serializers.IntegerField()


class BASFingerprintSerializer(serializers.ModelSerializer):
    class Meta:
        model = BASFingerprint
        fields = ['pay_date', 'value', 'machine']


INCREASE = (
    ("MACHINE", "MACHINE"),
    ("FINGERPRINT", "FINGERPRINT"),
)


class IncreasePayDateSerializer(serializers.Serializer):
    months = serializers.IntegerField()
    id = serializers.CharField()
    type = serializers.ChoiceField(choices=INCREASE)

    def update(self):
        def add_months(source_date, months=1):
            month = source_date.month - 1 + months
            year = source_date.year + month // 12
            month = month % 12 + 1
            day = min(source_date.day, calendar.monthrange(year, month)[1])
            return datetime.date(year, month, day)

        data = self.validated_data
        if data['type'] == 'MACHINE':
            machine = Machine.objects.get(ip_address=self.validated_data['id'])
            new_date = add_months(machine.pay_date, self.validated_data['months'])
            setattr(machine, 'pay_date', new_date)
            machine.save()
        if data['type'] == 'FINGERPRINT':
            fingerprint = BASFingerprint.objects.get(pk=int(data['id']))
            new_date = add_months(fingerprint.pay_date, self.validated_data['months'])
            setattr(fingerprint, 'pay_date', new_date)
            fingerprint.save()


class ProxyListSerializers(serializers.Serializer):
    machine = serializers.CharField()
    proxy_list = serializers.CharField()


class VideoTitlesSerializer(serializers.Serializer):
    video_title = serializers.CharField()
    threads = serializers.IntegerField()


class VideoDataIdSerializer(serializers.Serializer):
    id = serializers.IntegerField()


class VideoDataTitleSerializer(serializers.Serializer):
    video_title = serializers.IntegerField()


class FilterVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoData
        fields = ["video_title"]


class ClientTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientTicket
        fields = "__all__"


class ClientTicketResponse(serializers.Serializer):
    result = serializers.BooleanField
    data = ClientTicketSerializer(many=False)


VIDEO_STATUS = (
    ("NEW", "NEW"),
    ("IN_PROCESSING", "IN_PROCESSING"),
    ("IN_PROGRES", "IN_PROGRES"),
    ("END", "END"),
    ("UPDATED", "UPDATED"),
    ("ON_STOP", "ON_STOP"),
)


class VideoListSerializer(serializers.Serializer):
    limit = serializers.IntegerField(required=False)
    offset = serializers.IntegerField(required=False)
    search_value = serializers.CharField(required=False)
    machine = serializers.CharField(required=False)


class VideoListAnswerSerializer(serializers.Serializer):
    num_pages = serializers.IntegerField()
    data = GetRequestVideoDataSerializer(many=True)


class VideoListFilterSerializer(serializers.Serializer):
    limit = serializers.IntegerField(required=False)
    offset = serializers.IntegerField(required=False)
    search_value = serializers.CharField(required=False)
    machine = serializers.CharField(required=False)
    views__gte = serializers.IntegerField(required=False)
    views__lte = serializers.IntegerField(required=False)
    current_view__gte = serializers.IntegerField(required=False)
    current_view__lte = serializers.IntegerField(required=False)
    threads__gte = serializers.IntegerField(required=False)
    threads__lte = serializers.IntegerField(required=False)
    status = serializers.ChoiceField(choices=VIDEO_STATUS, required=False)
    status__in = serializers.ChoiceField(choices=VIDEO_STATUS, required=False)
    created_at__gte = serializers.DateTimeField(required=False)
    created_at__lte = serializers.DateTimeField(required=False)
    updated_at__gte = serializers.DateTimeField(required=False)
    updated_at__lte = serializers.DateTimeField(required=False)
    tag_before = serializers.CharField(required=False)
    updated_by__username = serializers.CharField(required=False)
