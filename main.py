import asyncio
import logging

from aiogram.utils import executor

from commands.default_cmd import set_bot_menu
from loader import db_connect, dp
from handlers.command.command_handlers import *
from handlers.callback.callback_handlers import *
from handlers.message.message_hendlers import *
# from handlers import *

if __name__ == '__main__':
    # logger = logging.getLogger()
    logging.basicConfig(level=logging.INFO)

    db_init = asyncio.get_event_loop()
    db_init.run_until_complete(db_connect.initial())


    logging.info('Бот запущен')
    executor.start_polling(dp, on_startup=set_bot_menu, skip_updates=True)