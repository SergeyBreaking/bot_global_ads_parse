from io import BytesIO

from aiogram.dispatcher import FSMContext
from aiogram.types import Message, InlineKeyboardButton

from config.bot_config.data import config_msg
from database.models import *
from loader import dp, db_connect, bot
from states.states import States
from utils.ad_info import announcement_text
from utils.keyboards.keyboards_and_buttons import page_switch_buttons, build_keyboard, add_rows_keyboard
from utils.keyboards.keyboards_generate import keyboard_ads, keyboard_main_menu, keyboard_editprofile, \
    keyboard_add_ad
from utils.msg_manager import MSGManager as MesMen
from utils.user_check import user_check


# Хендлер start
@dp.message_handler(commands=['start'], state="*")
async def start_bot(message: Message, state: FSMContext):
    await state.finish()
    await MesMen.add_msg_to_del(message)

    user = await user_check(message)

    if not user.city_id:
        await MesMen.del_msgs(message)
        msg = await message.answer(config_msg.get('NO_LOCATION'))

        await MesMen.add_msg_to_del(msg)
    else:
        await menu(message, state)


@dp.message_handler(commands=['help'], state="*")
async def help_def(message: Message):
    help_text = config_msg.get('HELP')
    await MesMen.add_msg_to_del(message)
    msg = await message.answer(help_text)

    await MesMen.add_msg_to_del(msg)


@dp.message_handler(commands=['change_location'], state="*")
async def change_location(message: Message, state: FSMContext):
    await state.finish()
    # await message.delete()

    keyboard = await keyboard_ads(page_num=0)
    await MesMen.del_msgs(message)
    msg = await message.answer('🗺 Выберите город:', reply_markup=keyboard)

    await MesMen.add_msg_to_del(msg)
    await States.change_location_city.set()


# Хендлер menu
@dp.message_handler(commands=['menu'], state="*")
async def menu(message: Message, state: FSMContext):
    await state.finish()
    await MesMen.add_msg_to_del(message)

    user = await user_check(message)

    await MesMen.del_msgs(message)
    if not user.city_id:
        msg = await message.answer(config_msg.get('NO_LOCATION'))

    else:
        await States.start_current_category.set()
        keyboard = await keyboard_main_menu(message)
        msg = await message.answer('Выберите категорию', reply_markup=keyboard, allow_sending_without_reply=True)

    await MesMen.add_msg_to_del(msg)


# Хендлер edit_profile
@dp.message_handler(commands=['edit_profile'], state="*")
async def profile(message: Message, state: FSMContext):
    await state.finish()

    await MesMen.add_msg_to_del(message)

    user = await user_check(message)

    await MesMen.del_msgs(message)
    if not user.city_id:
        msg = await message.answer(config_msg.get('NO_LOCATION'))
        # await MesMen.add_msg_to_del(msg)
    else:
        await States.edit_profile.set()
        keyboard, send_message = await keyboard_editprofile(message)
        if user.photo_id:
            msg = await bot.send_photo(message.chat.id, photo=user.photo_id, caption=send_message,
                                       reply_markup=keyboard)
            # await MesMen.add_msg_to_del(msg)
        else:
            msg = await bot.send_photo(message.chat.id, photo=open('static/anonim.jpg', 'rb'),
                                       caption=send_message,
                                       reply_markup=keyboard)

    await MesMen.add_msg_to_del(msg)


# Хендлер my_announcements
@dp.message_handler(commands=['my_announcements'], state="*")
async def my_announcements(message: Message, state: FSMContext):

    await MesMen.add_msg_to_del(message)
    await States.ad_menu.set()
    state_data = await state.get_data()
    page = state_data.get('page', 0)

    ads = await db_connect.get_row(Ad, to_many=True, order_by='date', user_id=message.chat.id)
    if ads:
        try:
            user = await db_connect.get_row(User, id=ads[page].user_id)
        except:
            page = 0
            user = await db_connect.get_row(User, id=ads[page].user_id)
        ad_message = announcement_text(ads[page], user)
        page_buttons = await page_switch_buttons(page, len(ads))
        keyboard = await build_keyboard(button_val=page_buttons, row_width=3)

        await state.update_data(edit_ad=ads[page].id)
        keyboard.add(InlineKeyboardButton(f"🛠 Редактировать", callback_data=f'edit_ad_{ads[page].id}'))
        if len(ads) < await db_connect.get_row(UserAds.ads_month, id=1):
            keyboard = await add_rows_keyboard(keyboard, ['add_ad'])
        keyboard = await add_rows_keyboard(keyboard, ['back_from_start'])

        if ads[page].photo_url:
            photo = ads[page].photo_url
        else:
            photo = BytesIO(b'')
            with open("static/Screenshot_26-4.jpg", "rb") as f:
                photo.write(f.read())
                photo.seek(0)

        await MesMen.del_msgs(message)
        msg = await bot.send_photo(
            message.chat.id,
            photo=photo,
            caption=ad_message[:1024],
            parse_mode="HTML",
            reply_markup=keyboard
        )
    else:
        keyboard = await build_keyboard(['add_ad', 'back_to_menu'])
        await MesMen.del_msgs(message)
        msg = await message.answer("Нет доступных объявлений.", reply_markup=keyboard)

    await MesMen.add_msg_to_del(msg)


# Хендлер view_ad
@dp.message_handler(commands=['view_ad'], state="*")
async def view_ad(message: Message, state: FSMContext):
    await state.finish()
    await MesMen.add_msg_to_del(message)
    user = await db_connect.get_row(User, id=message.chat.id)

    if not user.city_id:
        await message.answer(config_msg.get('NO_LOCATION'))
        await MesMen.del_msgs(message)
        await MesMen.add_msg_to_del(message)
    else:
        await menu(message, state)


@dp.message_handler(commands=['add_ad'], state="*")
async def add_ad_cmd(message: Message, state: FSMContext):
    await state.finish()
    await MesMen.add_msg_to_del(message)
    await States.ad_menu.set()
    user = await db_connect.get_row(User, id=message.chat.id)

    await MesMen.del_msgs(message)
    if not user.city_id:
        msg = await message.answer(config_msg.get('NO_LOCATION'))

    else:
        keyboard = await keyboard_add_ad(message)
        if keyboard:
            await state.update_data(back=menu)
            keyboard = await add_rows_keyboard(keyboard, ['back'])
            msg = await message.answer('Выберите категорию ', reply_markup=keyboard)
            # await MesMen.add_msg_to_del(msg)
        else:
            permissions_count = await db_connect.get_row(UserAds, id=1)
            msg = await message.answer(f'Нельзя создавать больше {permissions_count.ads_month} объявлений')
            # await MesMen.add_msg_to_del(msg)
            await menu(message, state)

    await MesMen.add_msg_to_del(msg)
