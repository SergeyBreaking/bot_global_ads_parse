import asyncio
from abc import ABC
from contextlib import suppress

from aiogram.types import Message
from aiogram.utils.exceptions import MessageToDeleteNotFound

from database.models import DelMsg
from loader import db_connect, bot

class MSGManager(ABC):
    start_messages = {}
    @classmethod
    async def add_msg_to_del(cls, message: Message):
        # if message.text != 'start':
        cls.start_messages.setdefault(message.chat.id, message.message_id)
        try:
            chat_id = message.chat.id
            message_id = message.message_id
            user_tg_id = message.from_user.id
            task = [asyncio.create_task(await asyncio.to_thread(db_connect.write, DelMsg, chat_id=chat_id, message_id=message_id, user_tg_id=user_tg_id))]
            await asyncio.gather(*task)
        except Exception:
            pass

    @classmethod
    async def del_msgs(cls, message):
        chat_id: int = message.chat.id
        def_msg = cls.start_messages.get(message.chat.id)
        records = await db_connect.get_row(DelMsg, to_many=True, chat_id=chat_id)
        tasks = []
        if records:
            for record in records:
                if record.message_id != def_msg:
                    tasks.append(asyncio.create_task(await asyncio.to_thread(bot.delete_message, chat_id=record.chat_id, message_id=record.message_id)))
                    tasks.append(asyncio.create_task(await asyncio.to_thread(db_connect.delete_rows, DelMsg, id=record.id)))
            # tasks.append(asyncio.create_task(await asyncio.to_thread(db_connect.del_has_rows, records)))
            with suppress(MessageToDeleteNotFound):
                await asyncio.gather(*tasks)
