# import configparser

from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
# from telethon import TelegramClient, events




@extend_schema_view(
    post=extend_schema(
        description='BAS конфигурация',
    ),
)
@api_view(['POST'])
def parse_seo_data(request):


    # bot_username = 'CheckSEOBot'
    # api_id = 25913535
    # api_hash = 'd960f3b25bd61ab333b35f8229ec583f'
    # session = '6281216288596'
    # url = 'https://youtu.be/TsiQjxRL9ZA'
    #
    # path_session = 'sessions/' + session + '.session'
    #
    # list_words_to_exclude = ["👀", "👍", "🔗"]
    #
    # with TelegramClient(path_session, api_id, api_hash) as client:
    #     entity = client.get_entity(bot_username)
    #     client.send_message(entity=entity, message=url)
    #
    #     async def filter_text(event):
    #         for word in list_words_to_exclude:
    #             if word in event.raw_text:
    #                 return True
    #         return False
    #
    #     @client.on(events.MessageEdited(chats=bot_username, incoming=True, func=filter_text))
    #     async def handler(event):
    #         response = event.message.message
    #         print(response)
    #         await client.disconnect()
    #
    #     client.run_until_disconnected()

    return Response(status=status.HTTP_200_OK)
