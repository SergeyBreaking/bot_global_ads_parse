from datetime import datetime

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from database.models import User, City, Ad, Category, UserAds
from loader import db_connect
from utils.keyboards.keyboards_and_buttons import build_keyboard, add_rows_keyboard, page_switch_buttons

BUTTONS_PER_ROW = 3  # Количество кнопок в одной строке
ROWS_PER_PAGE = 6  # Количество строк на одной "странице"


async def keyboard_ads(page_num):
    cities = await db_connect.get_row(City, to_many=True, order_by='name')
    total_pages = (len(cities) + BUTTONS_PER_ROW * ROWS_PER_PAGE - 1) // (BUTTONS_PER_ROW * ROWS_PER_PAGE)
    if 0 <= page_num <= total_pages:
        keyboard = InlineKeyboardMarkup(row_width=BUTTONS_PER_ROW)

        start_idx = page_num * BUTTONS_PER_ROW * ROWS_PER_PAGE
        end_idx = start_idx + BUTTONS_PER_ROW * ROWS_PER_PAGE

        city_rows = [cities[i:i + BUTTONS_PER_ROW] for i in range(start_idx, end_idx, BUTTONS_PER_ROW)]

        for row in city_rows:
            row_buttons = [InlineKeyboardButton(city.name, callback_data=f'edit_city_{city.id}') for city in row]
            keyboard.row(*row_buttons)

        navigation_row = await page_switch_buttons(page_num, total_pages)

        keyboard.row(*navigation_row)
        keyboard = await add_rows_keyboard(keyboard, ['back', 'back_to_menu'])

        return keyboard


async def keyboard_main_menu(message: Message):
    sub_buttons = []
    buttons = []

    all_categories = await db_connect.get_row(Category, to_many=True, order_by='id')
    user = await db_connect.get_row(User, id=message.chat.id)
    city = await db_connect.get_row(City, id=user.city_id)
    all_ads = await db_connect.get_row(Ad, to_many=True, location=city.name, status=True)

    if all_ads:
        invalid_ads_id = [ad.id for ad in all_ads if ad.date < datetime.today()]
        if invalid_ads_id:
            for ads_id in invalid_ads_id:
                await db_connect.update_row(Ad, filter_by={'id': int(ads_id)}, status=False)
            all_ads = await db_connect.get_row(Ad, to_many=True, location=city.name, status=True)

        all_ads = [row.category for row in all_ads]

    if all_categories:
        for row in all_categories:
            if all_ads and row.category in all_ads:
                if len(row.category) >= 13:
                    sub_buttons.append(
                        InlineKeyboardButton(row.category, callback_data=f'all_category_view_ad_other_{row.id}'))
                else:
                    buttons.append(
                        InlineKeyboardButton(row.category, callback_data=f'all_category_view_ad_other_{row.id}'))
            if row.category == '🎥 Кино':
                buttons.append(InlineKeyboardButton(row.category, callback_data=f'movie'))

            elif row.category == '🎵 Концерты':
                buttons.append(InlineKeyboardButton(row.category, callback_data=f'concert'))
    keyboard = InlineKeyboardMarkup(row_width=3).add(*buttons)

    for button in sub_buttons:
        keyboard.add(button)

    return keyboard


async def keyboard_add_ad(message: Message):
    all_ads = await db_connect.get_row(Ad, to_many=True, user_id=message.chat.id)
    all_ads = all_ads if all_ads else []
    permissions_count = await db_connect.get_row(UserAds, id=1)

    if len(all_ads) < permissions_count.ads_month:
        all_categories = await db_connect.get_row(Category, to_many=True, order_by='id')
        buttons = []
        sub_buttons = []

        for row in all_categories[1:]:
            if '🎵 Концерты' in row.category:
                continue
            if len(row.category) >= 13:
                sub_buttons.append(InlineKeyboardButton(
                    row.category,
                    callback_data=f'add_category_{row.id}'
                ))
            else:
                buttons.append(InlineKeyboardButton(
                    row.category,
                    callback_data=f'add_category_{row.id}'
                ))
        keyboard = InlineKeyboardMarkup(row_width=3).add(*buttons)

        for row in sub_buttons:
            keyboard.add(row)
        return keyboard


async def keyboard_editprofile(message: Message):
    button_names = ['edit_name_profile', 'edit_photo_profile', 'edit_city_profile', 'edit_contact_profile']
    keyboard = await build_keyboard(buttons_names=button_names, row_width=2)

    keyboard = await add_rows_keyboard(keyboard, ['my_announcements', 'back_to_menu'])
    user = await db_connect.get_row(User, id=message.chat.id)
    city = await db_connect.get_row(City, id=user.city_id)

    text_not = 'Не заполнено'
    send_message = (
        f'Информация о профиле:\n' 
        f'Имя: {user.name if user.name is not None else text_not} \n' 
        f'Телефон: {user.contact if user.contact is not None else text_not}\n' 
        f'Telegram ID: {user.id if user.id is not None else text_not} \n' 
        f'Username: ' 
        f'{"@" + user.username if user.username is not None else text_not}\n' 
        f'Локация: {city.name if city.name is not None else text_not}'
    )

    return keyboard, send_message
