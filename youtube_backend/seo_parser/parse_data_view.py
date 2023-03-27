
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from seo_parser.models import SeoBot
from seo_parser.config import config
from seo_parser.serializer import SeoBotSerializer, VideoUrlSerializer
from video_models.models import VideoData


@extend_schema_view(
    post=extend_schema(
        description='SEO данные по ссылке',
        responses=SeoBotSerializer,
        request=VideoUrlSerializer
    ),
)
@api_view(['POST'])
def get_data(request):
    char_filter = ["👀", "👍", "🔗"]
    bot = SeoBot(
        api_id=int(config.api_id.get_secret_value()),
        bot_username=config.bot_username.get_secret_value(),
        api_hash=config.api_hash.get_secret_value(),
        session=config.session.get_secret_value(),
        url=request.data['url'],
        split_string=config.split_string,
        char_filter=char_filter
    )
    if bot.parse_seo_data():
        data = bot.format_seo_data()
        print(data)
        serializer = SeoBotSerializer(data={"result": True, "data": data['tags_raiting'], 'views': data['views']},
                                      many=False)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data)
    return Response({"result": False}, status=status.HTTP_200_OK)


def seo_data_by_url(url: str, video_id):
    char_filter = ["👀", "👍", "🔗"]
    bot = SeoBot(
        api_id=int(config.api_id.get_secret_value()),
        bot_username=config.bot_username.get_secret_value(),
        api_hash=config.api_hash.get_secret_value(),
        session=config.session.get_secret_value(),
        url=url,
        split_string=config.split_string,
        char_filter=char_filter
    )
    if bot.parse_seo_data():
        data = bot.format_seo_data()
        curr_tag = data['tags_raiting'][-1]
        VideoData.objects.filter(pk=video_id).update(
            tag_for_search=curr_tag,
            status='UPDATED'
        )
        return True

    return False
