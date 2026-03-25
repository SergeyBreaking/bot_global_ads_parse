from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


async def build_keyboard(buttons_names: list = None, button_val: list = None, row_width: int = 1):
    if button_val:
        keyboard = InlineKeyboardMarkup(len(button_val))
        keyboard.add(*button_val)
    elif buttons_names:
        keyboard = InlineKeyboardMarkup(row_width)
        keyboard.add(*[all_buttons.get(name) for name in buttons_names if all_buttons.get(name)])
    else:
        keyboard = InlineKeyboardMarkup(row_width)
    return keyboard


async def add_rows_keyboard(keyboard: InlineKeyboardMarkup, buttons_names: list):
    for name in buttons_names:
        keyboard.row(all_buttons[name])
    return keyboard


async def page_switch_buttons(current_page_num: int, all_pages_num: int):
    page_buttons = all_buttons['page_buttons'].copy()
    page_buttons['next_page'].callback_data = 'page_' + str(current_page_num + 1)
    page_buttons['preview_page'].callback_data = 'page_' + str(current_page_num - 1)
    page_buttons['current_page'].text = f'{current_page_num + 1}/{all_pages_num}'
    page_buttons['current_page'].callback_data = 'none'
    if all_pages_num == 1:
        return [page_buttons['current_page']]
    elif current_page_num == 0:
        return [page_buttons['current_page'], page_buttons['next_page']]
    elif current_page_num == all_pages_num - 1:
        return [page_buttons['preview_page'], page_buttons['current_page']]
    else:
        return [page_buttons['preview_page'], page_buttons['current_page'], page_buttons['next_page']]


all_buttons = {
    'edit_name_profile': InlineKeyboardButton('⚠️ Имя', callback_data='edit_name'),
    'edit_photo_profile': InlineKeyboardButton('📸 Фото', callback_data='edit_photo'),
    'edit_city_profile': InlineKeyboardButton('🌍 Город', callback_data='edit_city'),
    'edit_contact_profile': InlineKeyboardButton('📱 Телефон', callback_data='edit_contact'),
    'my_announcements': InlineKeyboardButton('📄 Мои объявления', callback_data='my_announcements'),
    'add_ad': InlineKeyboardButton('Добавить обьявление', callback_data='add_ad'),
    'back_from_start': InlineKeyboardButton(f"🔙 Назад", callback_data='back_from_start'),
    'cancel': InlineKeyboardButton(f"Отмена", callback_data='back'),

    'back_to_menu': InlineKeyboardButton(f"🏠 Назад в меню", callback_data='back_to_menu'),

    'back': InlineKeyboardButton('⬅️ Назад', callback_data=f'back'),
    'back_to_ad': InlineKeyboardButton('⬅️ Назад', callback_data=f'back_to_ad'),
    'full_description': InlineKeyboardButton("Полное описание", callback_data='full_description'),
    'page_buttons': {
        'next_page': InlineKeyboardButton('➡️', callback_data=''),
        'preview_page': InlineKeyboardButton('⬅️', callback_data=''),
        'current_page': InlineKeyboardButton('', callback_data='')
    },
    '🎥 Кино': InlineKeyboardButton('🎥 Кино', callback_data=f'movie'),
    '🎵 Концерты': InlineKeyboardButton('🎵 Концерты', callback_data=f'concert')
}
