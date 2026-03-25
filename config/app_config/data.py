import os
from dotenv import dotenv_values


try:
    if os.path.exists('./config/app_config/.config'):
        config = dotenv_values('./config/app_config/.config')
    else:
        raise FileExistsError('Не найден .config')
except FileExistsError:
    raise
