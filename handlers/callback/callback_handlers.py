import textwrap
from contextlib import suppress
from datetime import timedelta, datetime, date
from io import BytesIO

from aiogram.dispatcher import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InputMediaPhoto, InputFile, InlineKeyboardMarkup
from aiogram.types.input_file import _WebPipe
from aiogram.utils.callback_data import CallbackData
from aiogram_calendar import SimpleCalendar, simple_cal_callback
from aiogram_calendar.simple_calendar import calendar_callback
from aiogram_timepicker.panel import FullTimePicker, full_timep_callback

from config.bot_config.bot_categories import category
from database.models import User, City, Ad, Category, UserAds
from handlers.command.command_handlers import menu, profile, add_ad_cmd, my_announcements
from loader import dp, db_connect, bot
from states.states import States
from utils.ad_info import all_info, announcement_text, other_ad_text
from utils.get_events_to_date import get_current_events, event_description
from utils.keyboards.keyboards_and_buttons import page_switch_buttons, add_rows_keyboard, build_keyboard
from utils.keyboards.keyboards_generate import keyboard_ads
from utils.msg_manager import MSGManager as MesMen


# Выобор города

@dp.callback_query_handler(
    lambda callback: callback.data.startswith('edit_city_'),
    state=[States.change_location_city, States.edit_profile]
)
async def process_edit_city(callback: CallbackQuery, state: FSMContext):


    print(f'{callback.data=}')
    city_id = int(callback.data.split('_')[-1])
    user_id = callback.from_user.id
    await db_connect.update_row(User, filter_by={'id': user_id}, city_id=city_id)

    await MesMen.del_msgs(callback.message)
    if await state.get_state() == 'States:change_location_city':
        return await menu(callback.message, state)
    else:
        return await profile(callback.message, state)

    # await callback.message.delete()

@dp.callback_query_handler(lambda c: c.data.startswith('edit_city_'), state=States.ad_location)
async def process_edit_city_for_ad(callback: CallbackQuery, state: FSMContext):
    state_data = await state.get_data()
    ad_id = state_data.get('ad_id', '')

    city_id = int(callback.data.split('_')[-1])
    city = await db_connect.get_row(City, id=city_id)

    user_id = callback.message.chat.id
    ad = await db_connect.get_row(Ad, to_many=True, user_id=user_id)
    ad = ad[-1]
    ad_id = state_data.get('ad_id', ad.id)
    await db_connect.update_row(Ad, filter_by={'user_id': user_id, 'id': int(ad_id)}, location=city.name)
    info_data = await all_info(callback.message, 'create', ad_id)
    msg = await callback.message.answer_photo(**info_data)
    await MesMen.del_msgs(callback.message)
    await MesMen.add_msg_to_del(msg)

@dp.callback_query_handler(lambda callback: callback.data.startswith('page_'), state=States.change_location_city)
async def city_pages(callback: CallbackQuery, state: FSMContext):

    await MesMen.add_msg_to_del(callback.message)
    await MesMen.del_msgs(callback.message)

    try:
        page_num = int(callback.data.split('_')[-1])
    except:
        page_num = 0

    keyboard = await keyboard_ads(page_num)

    msg = await bot.send_message(
        chat_id=callback.message.chat.id,
        text='🗺 Выберите город:',
        reply_markup=keyboard
    )

    await MesMen.add_msg_to_del(msg)


# Выбор и обработка категорий

@dp.callback_query_handler(state=[States.category_pages, States.start_current_category])
async def category_router(callback: CallbackQuery, state: FSMContext):
    state_data = await state.get_data()
    page = int(callback.data.split('_')[-1]) if 'page' in callback.data else state_data.get('page', 0)
    await state.update_data(page=page)
    print(f'88 {callback.data=}')
    funcs = {
        'movie': start_current_category,
        'concert': start_current_category,
        'category_pages': category_pages,
        'full_description': get_full_description,
        'back': state_data.get('back'),
    }
    func = funcs.get(callback.data, category_pages)
    if func is menu:
        return await func(callback.message, state)
    elif 'all_category_view_ad_other' in callback.data:
        await view_other_ad(callback, state)
    else:
        return await func(callback, state)


@dp.callback_query_handler(state=States.start_current_category)
async def start_current_category(callback: CallbackQuery, state: FSMContext):

    await MesMen.add_msg_to_del(callback.message)
    await MesMen.del_msgs(callback.message)

    state_data = await state.get_data()
    category_name = state_data.get('category_name')
    category_name = category_name if category_name else callback.data

    profile_user = await db_connect.get_row(User, id=callback.message.chat.id)
    city = await db_connect.get_row(City, id=profile_user.city_id)
    locations = await db_connect.get_row(
        model=category[category_name]['db']['location'],
        to_many=True,
        city=city.name
    )

    keyboard = InlineKeyboardMarkup(row_width=2)
    if locations:
        await States.change_location_name.set()
        await state.update_data(
            cur_category=category[category_name],
            category_name=category_name,
            profile_user=profile_user,
            city=city,
            locations=locations,
        )
        buttons = [
            InlineKeyboardButton(location.name, callback_data=f'location_id_{location.id}')
            for
            location in
            locations
        ]
        keyboard.add(*buttons)
        text = category[category_name]['change_location']

    else:
        text = category[category_name]['sorry']
    keyboard = await add_rows_keyboard(keyboard, ['back'])
    await state.update_data(back=menu)
    msg = await callback.message.answer(
        text=text,
        reply_markup=keyboard
    )

    await MesMen.add_msg_to_del(msg)


@dp.callback_query_handler(state=States.change_location_name)
async def change_location_name(callback: CallbackQuery, state: FSMContext):
    state_data = await state.get_data()
    if callback.data == 'back' and state_data.get('back') != change_location_name:
        return await menu(callback.message, state)

    await MesMen.add_msg_to_del(callback.message)
    if 'location_id' in callback.data:
        location_id = callback.data.split("_")[-1]
    else:
        location_id = state_data.get('location_id', callback.data.split("_")[-1])

    location = await db_connect.get_row(
        model=category[state_data.get('category_name')]['db']['location'],
        id=int(location_id)
    )

    await state.update_data(
        location_name=location.name,
        location_id=int(location_id),
        back=start_current_category
    )

    if category[state_data.get('category_name')]['change_date']:
        await States.change_date.set()

        calendar_markup = await SimpleCalendar().start_calendar()

        calendar_markup.add((InlineKeyboardButton(
            '⬅️ Назад',
            callback_data=calendar_callback.new("back", 0, 0, 1)
        )))
        text = f"Вы выбрали {location.name} выберите дату"

        await MesMen.del_msgs(callback.message)
        msg = await callback.message.answer(
            text=text,
            reply_markup=calendar_markup
        )

        await MesMen.add_msg_to_del(msg)

    else:
        await States.category_pages.set()
        await category_pages(callback, state)


@dp.callback_query_handler(simple_cal_callback.filter(), state=States.change_date)
async def process_simple_calendar(callback: CallbackQuery, callback_data: CallbackData, state: FSMContext):
    if callback_data.get('act') == 'back':
        await States.start_current_category.set()
        callback.data = 'back'
        return await category_router(callback, state)

    selected, date = await SimpleCalendar().process_selection(callback, callback_data)
    if selected:
        event_date = date.strftime('%d-%m-%Y')
        event_date_utc = str((date + timedelta(hours=0)).strftime("%s")) + '000'
        print(event_date_utc)

        await state.update_data(
            event_date=event_date,
            event_date_utc=event_date_utc
        )
        await States.category_pages.set()
        await category_pages(callback, state)


@dp.callback_query_handler(state=States.category_pages)
async def category_pages(callback: CallbackQuery, state: FSMContext):

    state_data = await state.get_data()


    await state.update_data(
        back=change_location_name if state_data['cur_category']['change_date'] else start_current_category)

    page = state_data.get('page', 0)

    events_list, events = await get_current_events(state_data)

    if events:
        event_id = events_list[page]
        await state.update_data(event_id=event_id)
        descr, wrapped_words = await event_description(event_id, events, state_data)

        page_buttons = await page_switch_buttons(page, len(events_list))
        keyboard = await build_keyboard(button_val=page_buttons)

        keyboard = await add_rows_keyboard(keyboard, ['back'])

        if len(wrapped_words) > 10:
            keyboard = await add_rows_keyboard(keyboard, ['full_description'])

        if page:
            image = InputFile(_WebPipe(events[event_id].img))

            msg = await bot.edit_message_media(chat_id=callback.message.chat.id,
                                               message_id=callback.message.message_id,
                                               media=InputMediaPhoto(image))
            await bot.edit_message_caption(caption=descr, chat_id=callback.message.chat.id,
                                           message_id=callback.message.message_id,
                                           reply_markup=keyboard
                                           )
        else:
            await MesMen.del_msgs(callback.message)
            msg = await bot.send_photo(callback.message.chat.id, photo=events[event_id].img, caption=descr,
                                       reply_markup=keyboard)


    else:
        if state_data['cur_category']['change_date']:
            await States.change_date.set()
            keyboard = await SimpleCalendar().start_calendar()
            keyboard.add((InlineKeyboardButton(
                '⬅️ Назад',
                callback_data=calendar_callback.new("back", 0, 0, 1)
            )))
        else:
            keyboard = await build_keyboard()
            keyboard = await add_rows_keyboard(keyboard, ['back'])
        text = category[state_data.get('category_name')]['no_events']
        await state.update_data(back=start_current_category)

        await MesMen.del_msgs(callback.message)
        msg = await callback.message.answer(
            text=text,
            reply_markup=keyboard
        )

    await MesMen.add_msg_to_del(msg)


@dp.callback_query_handler(lambda c: c.data.startswith('full_description'))
async def get_full_description(callback_query: CallbackQuery, state: FSMContext):
    state_data = await state.get_data()
    cur_category = state_data['cur_category']
    event_id = state_data.get('event_id')
    event = await db_connect.get_row(cur_category['db']['event'], id=int(event_id))

    text = f'🗒 Описание: {event.about}\n'

    keyboard = await build_keyboard(buttons_names=['back'])

    await state.update_data(back=category_pages)
    await bot.edit_message_caption(
        caption=text,
        chat_id=callback_query.message.chat.id,
        message_id=callback_query.message.message_id,
        reply_markup=keyboard
    )
    await MesMen.add_msg_to_del(callback_query.message)

@dp.callback_query_handler(state=States.view_other_ad)
async def view_other_ad(callback: CallbackQuery, state: FSMContext):
    await States.view_other_ad.set()
    state_data = await state.get_data()

    ads = state_data.get(f'other_ad_list')
    if not ads:
        ad_id = callback.data.split('_')[-1]
        category_name = await db_connect.get_row(Category.category, id=int(ad_id))
        ads = await db_connect.get_row(
            Ad,
            to_many=True,
            order_by='date',
            filter={'filter': Ad.date >= date.today()},
            category=category_name,
            status=True
        )
        await state.update_data(other_ad_list=ads)

    if callback.data == 'full_description':
        keyboard = await build_keyboard(buttons_names=['back_to_ad'])
        await bot.edit_message_caption(
            caption=ads[0].description,
            chat_id=callback.message.chat.id,
            message_id=callback.message.message_id,
            reply_markup=keyboard
        )
        await MesMen.add_msg_to_del(callback.message)
    elif callback.data == 'back_to_ad':
        callback.data = f'page_{state_data["ad_page"]}'
        await callback.message.delete()
        return await view_other_ad(callback, state)
    elif callback.data == 'back':
        # await state.finish()
        return await menu(callback.message, state)
    else:

        page = int(callback.data.split('_')[-1]) if 'page' in callback.data else 0

        user = await db_connect.get_row(User, id=ads[page].user_id)
        wrapped_words = textwrap.wrap(ads[0].description if ads[0].description is not None else 'Нет описания', 30)

        wrapped_description = ' '.join(wrapped_words[:5])
        ad_message = other_ad_text(ads[page], wrapped_description, user)
        await state.update_data(ad_page=page, ad_message=ad_message)

        page_buttons = await page_switch_buttons(page, len(ads))
        keyboard = await build_keyboard(button_val=page_buttons, row_width=3)
        if len(wrapped_words) > 10:
            keyboard = await add_rows_keyboard(keyboard, ['full_description'])
        keyboard = await add_rows_keyboard(keyboard, ['back'])

        if ads[page].photo_url:
            photo = ads[page].photo_url
        else:
            photo = BytesIO(b'')
            with open("static/Screenshot_26-4.jpg", "rb") as f:
                photo.write(f.read())
                photo.seek(0)
        msg = await bot.send_photo(
            callback.message.chat.id,
            photo=photo,
            caption=ad_message,
            reply_markup=keyboard
        )
        with suppress(Exception):
            await callback.message.delete()
        await MesMen.add_msg_to_del(msg)



@dp.callback_query_handler(lambda callback: callback.data == 'back_to_menu', state="*")
async def back_to_menu_callback(callback: CallbackQuery, state: FSMContext):
    await MesMen.add_msg_to_del(callback.message)
    state_data = await state.get_data()
    back_profile = state_data.get('back_to_menu')
    if back_profile:
        return await back_profile(callback.message, state)

    # await MesMen.del_msgs(callback.message)
    await menu(callback.message, state)


# Работа с профилем

@dp.callback_query_handler(
    state=[
        States.edit_profile,
        States.edit_name,
        States.edit_photo,
        States.edit_contact
    ]
)
async def edit_profile(callback: CallbackQuery, state: FSMContext):
    await state.update_data(back_to_menu=profile)
    messages = {
        'edit_name': 'Введите новое имя',
        'edit_photo': 'Отправьте новое фото профиля',
        'edit_city': city_pages,
        'edit_contact': 'Введите номер телефона',
        'my_announcements': ad_router,
        'back': profile
    }

    msg_get = messages.get(callback.data)
    if msg_get or 'page' in callback.data:
        if not isinstance(msg_get, str):
            if callback.data == 'back':
                return await msg_get(callback.message, state)
            elif 'page' in callback.data:
                return await city_pages(callback, state)
            return await msg_get(callback, state)

        text = msg_get
        await States.__getattribute__(States, callback.data).set()
        keyboard = await build_keyboard(['cancel'])
        msg = await bot.send_message(
            chat_id=callback.message.chat.id,
            text=text,
            reply_markup=keyboard
        )
        await MesMen.add_msg_to_del(msg)


# Мои обьявления


@dp.callback_query_handler(state=States.delete_my_announcement)
async def delete_my_announcement(callback: CallbackQuery, state: FSMContext):
    await States.delete_my_announcement.set()
    an_id = callback.data.split("_")[-1]
    if 'delete_my_announcement' in callback.data:

        kb = InlineKeyboardMarkup().add(
            InlineKeyboardButton('✅ Да', callback_data=f'yes_delete_{an_id}'),
            InlineKeyboardButton('❌ Нет', callback_data=f'no_delete_{an_id}')
        )
        msg = await callback.message.answer('Вы действительно хотите удалить?', reply_markup=kb)
        await MesMen.add_msg_to_del(msg)
    elif 'yes_delete' in callback.data:

        await db_connect.delete_rows(Ad, id=int(an_id))
        await MesMen.del_msgs(callback.message)

        return await my_announcements(callback.message, state)

    elif 'no_delete' in callback.data:
        await States.add_ad.set()
        await callback.message.delete()
        # await my_announcements(callback.message, state)

    await MesMen.add_msg_to_del(callback.message)


@dp.callback_query_handler(state=States.ad_menu)
async def ad_router(callback: CallbackQuery, state: FSMContext):
    state_data = await state.get_data()
    if 'page' in callback.data:
        page = callback.data.split('_')[-1]
        await state.update_data(page=int(page))
        return await my_announcements(callback.message, state)
    elif 'delete_my_announcements' in callback.data:
        await States.delete_my_announcement.set()
        return await delete_my_announcement(callback, state)
    funcs = {
        'add_ad': add_ad_cmd,
        'back': my_announcements,
        'my_announcements': my_announcements
    }
    func = funcs.get(callback.data)
    if func:
        if func is add_ad_cmd or menu or my_announcements:
            return await func(callback.message, state)
    else:
        return await add_ad(callback, state)

@dp.callback_query_handler(state=States.ad_menu)
async def add_ad(callback: CallbackQuery, state: FSMContext):
    state_data = await state.get_data()

    if 'edit' in callback.data:
        action = 'edit'
        id_anonc = callback.data.split("_")[-1]
        await state.update_data(ad_id=id_anonc)

    else:
        action = 'create'
        id_anonc = ''



    if 'add_category' in callback.data:
        await States.add_ad.set()

        await state.update_data(back=back_to_add_ad_cmd)
        user_id = callback.message.chat.id
        have_photo = await db_connect.get_row(Ad, to_many=True, user_id=user_id)
        have_photo = have_photo[-1] if have_photo else None
        category_id = callback.data.split("_")[-1]
        print(category_id)
        categories = await db_connect.get_row(Category, id=int(category_id))

        ad = await db_connect.write(Ad, user_id=user_id, category=categories.category)
        id_anonc = str(ad.id)
        await state.update_data(ad_id=id_anonc)
    elif 'edit_ad' in callback.data:
        await state.update_data(back=back_to_my_announcements)
        await States.add_ad.set()
    elif 'back' in callback.data:
        return await profile(callback.message, state)

    info_data = await all_info(callback.message, action, id_anonc)
    await MesMen.del_msgs(callback.message)
    msg = await callback.message.answer_photo(**info_data)
    await MesMen.add_msg_to_del(msg)

async def back_to_my_announcements(callback: CallbackQuery, state: FSMContext):
    return await my_announcements(callback.message, state)

async def back_to_add_ad_cmd(callback: CallbackQuery, state: FSMContext):
    # ads = await db_connect.get_row(Ad, to_many=True, user_id=callback.message.chat.id)
    # permissions = await db_connect.get_row(UserAds.ads_month, id=1)
    # if ads < permissions:
    #     return await add_ad_cmd(callback.message, state)
    return await my_announcements(callback.message, state)

@dp.callback_query_handler(state=[
    States.add_ad,
    States.ad_title,
    States.ad_photo,
    States.ad_description,
    States.ad_cost,
])
async def create_ad(callback: CallbackQuery, state: FSMContext):
    state_data = await state.get_data()
    messages = {
        'ad_title': 'Введите название объявления',
        'ad_photo': 'Отправьте фото',
        'ad_description': 'Введите описание',
        'ad_date': process_create_ad_date,
        'ad_cost': 'Введите стоимость',
        'ad_location': city_pages,
        'page': city_pages,
        'edit_city': process_edit_city_for_ad,
        'back': state_data.get('back'),
        'publish': publish_ad,
        'dont_pub': dont_publish_ad,
        'delete_my_announcements': delete_my_announcement
    }
    key = [key for key in messages.keys() if key in callback.data]
    msg_get = messages.get(*key) if key else None
    if msg_get:
        if not isinstance(msg_get, str):
            if 'ad_location' in key:
                callback.data = 'ad_location_0'
            # elif 'page' in callback.data:

            return await msg_get(callback, state)

        text = msg_get
        await States.__getattribute__(States, *key).set()
        keyboard = await build_keyboard(['cancel'])
        msg = await bot.send_message(
            chat_id=callback.message.chat.id,
            text=text,
            reply_markup=keyboard
        )
        await MesMen.add_msg_to_del(msg)


@dp.callback_query_handler(text='create_ad_date')
async def process_create_ad_date(callback: CallbackQuery, state: FSMContext):
    calendar_markup = await SimpleCalendar().start_calendar()

    msg = await callback.message.answer("Выберите дату", reply_markup=calendar_markup)
    await MesMen.add_msg_to_del(callback.message)
    await MesMen.add_msg_to_del(msg)
    await States.ad_date.set()


@dp.callback_query_handler(simple_cal_callback.filter(), state=States.ad_date)
async def process_simple_calendar(callback: CallbackQuery, callback_data: CallbackData, state: FSMContext):
    await state.update_data(create_ad_date=callback.data)
    simple_calendar = SimpleCalendar()
    selected, date = await simple_calendar.process_selection(callback, callback_data)
    if selected:
        select_date = date.strftime("%Y-%m-%d")
        date_now = datetime.date(datetime.today())

        year1, month1, day1 = map(int, str(date_now).split('-'))

        year2, month2, day2 = map(int, str(select_date).split('-'))

        td = datetime(year1, month1, day1)

        tm_bd = datetime(year2, month2, day2)


        if td <= tm_bd:
            mess = await callback.message.answer(
                "Выберите время: ",
                reply_markup=await FullTimePicker(label_select='Выбрать', label_cancel='Отмена').start_picker()
            )
            await MesMen.add_msg_to_del(mess)
            await States.next()

        else:
            calendar_markup = await SimpleCalendar().start_calendar()
            mess = await callback.message.answer("Нельзя выбирать дату которая в прошлом",
                                                 reply_markup=calendar_markup)
            await MesMen.add_msg_to_del(mess)
            await States.ad_date.set()


@dp.callback_query_handler(full_timep_callback.filter(), state=States.ad_datetime)
async def process_full_timepicker(callback: CallbackQuery, callback_data, state: FSMContext):
    date = await state.get_data()
    ad_id = date.get('ad_id', '')
    r = await FullTimePicker().process_selection(callback, callback_data)

    if r.selected:
        new_date = date["create_ad_date"] + ':' + callback.data
        list_date = str(new_date).split(':')

        year = int(list_date[2])
        month = int(list_date[3])
        day = int(list_date[4])
        hour = int(list_date[7])
        minute = int(list_date[8])
        second = int(list_date[9])

        date_time = datetime(year, month, day, hour, minute, second)

        user_id = callback.message.chat.id
        # ad = await db_connect.get_row(Ad, to_many=True, user_id=user_id)
        # ad = ad[-1]
        await db_connect.update_row(Ad, filter_by={'user_id': user_id, 'id': int(ad_id)}, date=date_time)
        info_data = await all_info(callback.message, 'create', ad_id)  # Вызов функции с информацией об объявлении
        await MesMen.del_msgs(callback.message)
        msg = await callback.message.answer_photo(**info_data)

        await MesMen.add_msg_to_del(msg)
        await States.add_ad.set()

    if callback_data['act'] == 'CANCEL':
        info_data = await all_info(callback.message, 'create', '')  # Вызов функции с информацией об объявлении
        await MesMen.del_msgs(callback.message)
        msg = await callback.message.answer_photo(**info_data)

        await MesMen.add_msg_to_del(msg)
        # await all_info(callback.message, 'create', '')  # Вызов функции с информацией об объявлении
        await States.add_ad.set()

@dp.callback_query_handler(lambda c: c.data.startswith('publish_'))
async def publish_ad(callback: CallbackQuery, state: FSMContext):
    ad_id = callback.data.split("_")[-1]
    user_id = callback.message.chat.id
    all_ads = await db_connect.get_row(Ad, to_many=True, user_id=user_id, status=True)
    all_ads = all_ads if all_ads else []
    ads_date = await db_connect.get_row(Ad, user_id=user_id, id=int(ad_id))
    user = await db_connect.get_row(User, id=int(user_id))

    if user.name is None and user.contact is None:
        await callback.answer('Заполните поля Имя и Телефон в профиле чтобы опубликовать')
    else:
        permissions_count = await db_connect.get_row(UserAds, id=1)
        permissions_count = permissions_count.ads_publish if permissions_count.ads_publish else 0

        if len(all_ads) < int(permissions_count):
            if ads_date.date <= datetime.today():
                await bot.answer_callback_query(callback.id, text='Нельзя публиковать объявления, дата проведения которого истекла', show_alert=True)
            else:
                # ad = await db_connect.get_row(Ad, to_many=True, user_id=user_id)
                # ad = ad[-1]
                await db_connect.update_row(Ad, filter_by={'user_id': user_id, 'id': int(ad_id)}, status=True)
                info_data = await all_info(callback.message, 'edit', ad_id)  # Вызов функции с информацией об объявлении
                await MesMen.del_msgs(callback.message)
                msg = await callback.message.answer_photo(**info_data)

                await MesMen.add_msg_to_del(msg)
        else:
            await callback.answer(f'Больше {permissions_count.ads_publish} нельзя публиковать')

@dp.callback_query_handler(lambda c: c.data.startswith('dont_pub'))
async def dont_publish_ad(callback: CallbackQuery, state: FSMContext):
    await callback.message.delete()
    user_id = callback.message.chat.id
    ad_id = callback.data.split('_')[-1]
    # ad = await db_connect.get_row(Ad, user_id=user_id, id=int(ad_id))
    # ad = ad[-1]
    await db_connect.update_row(Ad, filter_by={'user_id': user_id, 'id': int(ad_id)}, status=False)
    info_data = await all_info(callback.message, 'edit', ad_id)  # Вызов функции с информацией об объявлении
    await MesMen.del_msgs(callback.message)
    msg = await callback.message.answer_photo(**info_data)

    await MesMen.add_msg_to_del(msg)
