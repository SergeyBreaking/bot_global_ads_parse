from aiogram.types import Message

from database.models import User
from loader import db_connect


async def user_check(message: Message):
    user_id = message.chat.id
    username = message.chat.username

    return await db_connect.get_or_create_row(User, filter_by={'id': user_id}, id=user_id, username=username)
