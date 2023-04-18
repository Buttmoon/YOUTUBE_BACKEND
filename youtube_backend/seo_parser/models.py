import asyncio
import re
from urllib import request

from asgiref.sync import async_to_sync
from telethon import TelegramClient, events

from video_models.models import VideoData


class SeoBot:
    def __init__(self, api_id: int, bot_username: str, api_hash: str, session: str, url: str, split_string: str,
                 char_filter=None):
        self.api_id = api_id
        self.bot_username = bot_username
        self.api_hash = api_hash
        self.session = 'sessions/' + session + '.session'
        self.url = url
        self.char_filter = char_filter
        self.data = {}
        self.seo_header = ""
        self.split_string = split_string

    @async_to_sync
    async def parse_seo_data(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            async with TelegramClient(self.session, self.api_id, self.api_hash, loop=loop) as client:

                entity = await client.get_entity(self.bot_username)
                await client.send_message(entity=entity, message=self.url)

                async def filter_text(event):
                    for word in self.char_filter:
                        if word in event.raw_text:
                            return True
                    return False

                @client.on(events.MessageEdited(chats=self.bot_username, incoming=True, func=filter_text))
                async def handler(event):
                    self.seo_header = event.message.message.split(self.split_string)[0]
                    self.data = event.message.message.split(self.split_string)[1]

                    await client.disconnect()

                await client.run_until_disconnected()
        except Exception as ex:
            # await client.disconnect()
            print(f"Telegram error: {ex}")
            return False
        return True

    def format_seo_data(self):
        tag_list = self.data.split('\n')
        tag_data = []
        tag_seo_object = {}
        # print(self.seo_header)

        seo_views = self.seo_header.split('Views:')[1].split('\n')
        views = int(re.sub('\D', '', seo_views[0]))
        tag_seo_object['views'] = views

        iterator = 0

        for tag in tag_list:
            print(iterator)
            if tag:
                separated_tag = tag.split('#')
                tag_data.append({
                    "tag_title": separated_tag[0],
                    "tag_position": int(re.sub('\D', '', separated_tag[1]))
                })
                iterator += 1

            if iterator == 3:
                break

        if tag_data is not None:
            tag_seo_object['tags_raiting'] = tag_data
            self.data = tag_seo_object

        VideoData.objects.filter(video_url=self.url).update(bot_status=self.data)

        return self.data
