import os
from dotenv import dotenv_values


try:
    if os.path.exists('./config/bot_config/messages.config'):
        config_msg = dotenv_values('./config/bot_config/messages.config')
    else:
        raise FileExistsError('Не найден messages.config')
except FileExistsError:
    raise
