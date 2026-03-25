import os
import re

from aiogram.dispatcher import FSMContext
from aiogram.types import Message, ContentTypes

from database.models import User, Ad
from handlers.command.command_handlers import profile
from loader import dp, bot, db_connect
from states.states import States
from utils.ad_info import all_info
from utils.keyboards.keyboards_and_buttons import build_keyboard
from utils.resize_image import resize_image
from utils.msg_manager import MSGManager as MesMen


# Редактирование профиля

@dp.message_handler(state=States.edit_name)
async def edit_name_profile(message: Message, state: FSMContext):
    new_name = message.text
    if len(str(new_name)) <= 25:
        await db_connect.update_row(User, filter_by={'id': message.chat.id}, name=new_name)
        await profile(message, state)
    else:
        keyboard = await build_keyboard(['cancel'])
        text = 'Имя слишком большое, введите другое'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await MesMen.add_msg_to_del(message)
        await MesMen.add_msg_to_del(msg)


@dp.message_handler(content_types=ContentTypes.PHOTO, state=States.edit_photo)
async def process_edit_photo(message: Message, state: FSMContext):
    photo_url = message.photo[-1].file_id

    picture_name = f'{photo_url}.jpg'
    destination = os.path.join('./profile_img', picture_name)
    await bot.download_file_by_id(message.photo[-1].file_id, destination)

    with open(f'profile_img/{picture_name}', 'rb') as file:
        photo_data = file.read()
        await db_connect.update_row(User, filter_by={'id': message.chat.id}, photo_id=photo_data)

    await profile(message, state) # Вызов функции с информацией о профиле



@dp.message_handler(state=States.edit_contact)
async def process_edit_contact(message: Message, state: FSMContext):
    phone_number = message.text
    if re.match(r'^(\+7|8)9\d{9}$', phone_number):
        await db_connect.update_row(User, filter_by={'id': message.chat.id}, contact=phone_number)
        return await profile(message, state)
    else:
        keyboard = await build_keyboard(['cancel'])
        text = 'Введен недопустимый номер телефона. Пожалуйста, введите корректный номер.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await MesMen.add_msg_to_del(message)
        await MesMen.add_msg_to_del(msg)


# Редктирование обьявления
@dp.message_handler(state=States.ad_title)
async def ad_title(message: Message, state: FSMContext):

    state_data = await state.get_data()
    ad_id = state_data.get('ad_id', '')
    title = message.text

    user_id = message.chat.id
    ad = await db_connect.get_row(Ad, to_many=True, user_id=user_id)
    ad = ad[-1]

    await db_connect.update_row(Ad, filter_by={'user_id': user_id, 'id': int(ad_id)}, title=title)

    info_data = await all_info(message, 'create', ad_id)  # Вызов функции с информацией об объявлении
    await MesMen.del_msgs(message)
    msg = await message.answer_photo(**info_data)

    await MesMen.add_msg_to_del(msg)
    await States.add_ad.set()


@dp.message_handler(content_types=ContentTypes.PHOTO, state=States.ad_photo)
async def ad_photo(message: Message, state: FSMContext):
    state_data = await state.get_data()
    ad_id = state_data.get('ad_id', '')

    photo_url = message.photo[-1].file_id
    picture_name = f'{photo_url}.jpg'
    destination = os.path.join('./img', picture_name)
    photo_file = await bot.download_file_by_id(message.photo[-1].file_id, destination)
    print(message.photo[-1].width)
    print(message.photo[-1].height)
    resize_image(f'img/{picture_name}', (message.photo[-1].width, message.photo[-1].height), f'img/{picture_name}')

    # Читаем фотографию с локального компьютера
    with open(f'img/{picture_name}', 'rb') as file:
        photo_data = file.read()

    user_id = message.chat.id
    # ad = await db_connect.get_row(Ad, to_many=True, user_id=user_id)
    # ad = ad[-1]
    await db_connect.update_row(Ad, filter_by={'user_id': user_id, 'id': int(ad_id)}, photo_url=photo_data)

    info_data = await all_info(message, 'create', ad_id)  # Вызов функции с информацией об объявлении
    await MesMen.del_msgs(message)
    msg = await message.answer_photo(**info_data)

    await MesMen.add_msg_to_del(msg)
    await States.add_ad.set()


@dp.message_handler(state=States.ad_description)
async def ad_description(message: Message, state: FSMContext):
    state_data = await state.get_data()
    ad_id = state_data.get('ad_id', '')

    description = message.text
    if len(description) > 1020:
         await MesMen.add_msg_to_del(message)
         msg = await message.answer('Слишком большое описание. Разрешено не более 1020 знаков.')

    else:
        user_id = message.chat.id
        # ad = await db_connect.get_row(Ad, to_many=True, user_id=user_id)
        # ad = ad[-1]
        await db_connect.update_row(Ad, filter_by={'user_id': user_id, 'id': int(ad_id)}, description=description)

        info_data = await all_info(message, 'create', ad_id)  # Вызов функции с информацией об объявлении
        await MesMen.del_msgs(message)
        msg = await message.answer_photo(**info_data)
        await States.add_ad.set()

    await MesMen.add_msg_to_del(msg)


@dp.message_handler(state=States.ad_cost)
async def ad_cost(message: Message, state: FSMContext):
    state_data = await state.get_data()
    ad_id = state_data.get('ad_id', '')
    cost = message.text

    if cost.isdigit():
        cost_int = abs(int(cost))
        if cost_int <= 999999999:

            user_id = message.chat.id
            # ad = await db_connect.get_row(Ad, to_many=True, user_id=user_id)
            # ad = ad[-1]
            await db_connect.update_row(Ad, filter_by={'user_id': user_id, 'id': int(ad_id)}, cost=str(cost_int))
            info_data = await all_info(message, 'create', ad_id)  # Вызов функции с информацией об объявлении
            await MesMen.del_msgs(message)
            msg = await message.answer_photo(**info_data)

            await MesMen.add_msg_to_del(msg)
            await States.add_ad.set()
        else:
            msg = await message.answer("Стоимость объявления не должна превышать 999,999,999.")
            await MesMen.add_msg_to_del(msg)

    else:
        msg = await message.answer('Неверный ввод. Пожалуйста, введите стоимость в цифрах')
        await MesMen.add_msg_to_del(msg)
        await MesMen.add_msg_to_del(message)