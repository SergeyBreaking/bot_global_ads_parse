from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.exceptions import MessageToDeleteNotFound

from database.models import Ad, User, Category
from loader import db_connect
from utils.msg_manager import MSGManager as MesMen


async def all_info(message: Message, action, id_announcements=''):
    # if state:
    #     state_data = await state.get_data()
    #     id_announcements_callback = state_data.get('ad_id')
    # else:
    id_announcements_callback = '_' + id_announcements if id_announcements else ''
    try:
        await message.delete()
    except MessageToDeleteNotFound:
        pass
    await MesMen.add_msg_to_del(message)
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton('Название', callback_data=f'{action}_ad_title{id_announcements_callback}'),
        InlineKeyboardButton('Фото объявления', callback_data=f'{action}_ad_photo{id_announcements_callback}'),
        InlineKeyboardButton('Описание', callback_data=f'{action}_ad_description{id_announcements_callback}'),
        InlineKeyboardButton('Дата', callback_data=f'{action}_ad_date{id_announcements_callback}'),
        InlineKeyboardButton('Стоимость', callback_data=f'{action}_ad_cost{id_announcements_callback}'),
        InlineKeyboardButton('Локация', callback_data=f'{action}_ad_location{id_announcements_callback}'),
    )

    user_id = message.chat.id
    if action == 'create':
        kwargs = {'id': int(id_announcements)} if id_announcements != '' else {'user_id': user_id}
        have_photo = await db_connect.get_row(Ad, to_many=True, **kwargs)
        have_photo = have_photo[-1] if have_photo else None
    elif action == 'edit':
        have_photo = await db_connect.get_row(Ad, to_many=True, id=int(id_announcements))
        have_photo = have_photo[-1] if have_photo else None

    user = await db_connect.get_row(User, id=user_id)
    caption = announcement_text(have_photo, user)
    del_key = False
    if have_photo.title and \
            have_photo.description and \
            have_photo.date and \
            have_photo.cost and \
            have_photo.category and \
            have_photo.location and \
            not have_photo.status:
        if action == 'create':
            publish_id_callback = have_photo.id
        elif action == 'edit':
            publish_id_callback = id_announcements
        keyboard.add(
            InlineKeyboardButton('Опубликовать ✅', callback_data=f'publish_{publish_id_callback}')
        )
        keyboard.add(InlineKeyboardButton(f"🗑 Удалить",
                                          callback_data=f'delete_my_announcements_{have_photo.id}'))
        del_key = True

    if have_photo.status:
        if action == 'create':
            publish_id_callback = have_photo.id
        elif action == 'edit':
            publish_id_callback = id_announcements
        keyboard.add(
            InlineKeyboardButton('Снять с публикации ❌', callback_data=f'dont_pub_{publish_id_callback}')
        )
    if action == 'create':
        keyboard.add(InlineKeyboardButton(f"🔙 Назад", callback_data='back_from_start'))
    elif action == 'edit':
        category_id = await db_connect.get_row(Category, category=have_photo.category)
        if not del_key:
            keyboard.add(InlineKeyboardButton(f"🗑 Удалить",
                                              callback_data=f'delete_my_announcements_{have_photo.id}'))
        keyboard.add(InlineKeyboardButton(f"🔙 Назад",
                                          callback_data=f'back_from_view_my_announcements_{category_id.id}'))
    if have_photo.photo_url:
        data = {"photo": have_photo.photo_url, "caption": caption[:1024],
                "reply_markup": keyboard}

    else:
        data = {"photo": open('static/Screenshot_26-4.jpg', 'rb'), "caption": caption[:1024],
                "reply_markup": keyboard}

    return data


def announcement_text(announcement, user):
    text_not = "Не заполнено"
    caption = ('Обновленная информация объявления:\n'
               f'Название: {announcement.title if announcement.title else text_not}\n'
               f'ID: {announcement.id if announcement.id else text_not} \n'
               f'Дата: {str(announcement.date)[:-3] if announcement.date else text_not}\n'
               f'Описание: {announcement.description if announcement.description else text_not}\n'
               f'Стоимость: {announcement.cost + "₽" if announcement.cost else text_not}\n'
               f'Категория: {announcement.category if announcement.category else text_not}\n'
               f'User ID: {announcement.user_id if announcement.user_id else text_not} \n'
               f'Username: {"@" + user.username if user.username else text_not} \n'
               f'Имя: {user.name if user.name is not None else text_not}\n'
               f'Локация: {announcement.location if announcement.location else text_not} \n'
               f'Телефон: {user.contact if user.contact else text_not}\n'
               f'{"Опубликовано ✅" if announcement.status else "Не опубликовано ❌"}')
    return caption


def other_ad_text(ads, wrapped_description, user):

    ad_message = (
        f'Категория: {ads.category}\n'
        f'Название: {ads.title} \n'
        f'Дата: {str(ads.date)[:-3] if ads.date is not None else "Нет даты"}\n'
        f'Стоимость: {ads.cost}₽\n'
        f'Локация: {ads.location} \n'
        f'Описание: {wrapped_description + "..."}\n'
        
        f'Контакты:  \n'    
        f'Имя: {user.name}\n'
        f'Написать: @{user.username} \n' 
        f'Позвонить: {user.contact}\n'
    )
    return ad_message
