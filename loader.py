import asyncio

import requests
from aiogram import Bot, Dispatcher
from aiogram.contrib.fsm_storage.memory import MemoryStorage

from config.app_config.data import config
from config.bot_config.data import config_msg

from database.db_interface import BaseInterface


db_connect = BaseInterface(config.get('DB_URL'))
bot = Bot(token=config.get('BOT_TOKEN'))
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)
r = requests.post(f"https://api.telegram.org/bot{config.get('BOT_TOKEN')}/setMyDescription",
    data={"description": config_msg.get('START_MESSAGE')})




