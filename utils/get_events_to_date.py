import textwrap
from datetime import datetime

from loader import db_connect


async def get_current_events(state_data):
    events = {}
    events_list = list()

    cur_category = state_data['cur_category']
    category_name = state_data['category_name']
    city = state_data.get('city')
    location_name = state_data.get('location_name')
    event_date_utc = state_data.get('event_date_utc')
    if not event_date_utc:
        event_date_utc = str((datetime.utcnow().date()).strftime("%s")) + '000'
    locations = state_data.get('locations')

    locations_filter = (
        location
        for location
        in locations
        if location.city == city.name and location.name == location_name
    )

    for location in locations_filter:
        data = await query_data(category_name, cur_category, location, event_date_utc)
        location_to_events = await db_connect.get_row(**data)

        if location_to_events:
            for location_to_event in location_to_events:
                event_id = location_to_event.__getattribute__(cur_category['db']['attrs']['event_id'])
                event_from_location = await db_connect.get_row(
                    model=cur_category['db']['event'],
                    id=int(event_id)
                )

                all_times = await db_connect.get_row(
                    **{
                        'model': cur_category['db']['loc_to_time'],
                        'to_many': True,
                        f'location_to_{cur_category["sub_name"]}_id': str(location_to_event.id)
                    }
                )

                all_sort = sorted(all_time.time for all_time in all_times)
                event_from_location.all_time = ', '.join(all_sort)

                if not state_data.get('event_date'):
                    event_from_location.date = (
                        datetime
                        .utcfromtimestamp(int(location_to_event.data_value) / 1000)
                        .strftime('%d-%m-%Y')
                    )

                events_list.append(event_id)
                events[event_id] = event_from_location

    return events_list, events


async def query_data(category_name, cur_category, location, event_date_utc):
    if category_name == 'movie':
        data = {
            'model': cur_category['db']['location_to'],
            'to_many': True,
            'location_id': str(location.id),
            'data_value': str(event_date_utc)
        }
    elif category_name == 'concert':
        data = {
            'model': cur_category['db']['location_to'],
            'to_many': True,
            'order_by': 'data_value',
            'filter': {'filter': cur_category['db']['location_to'].data_value > event_date_utc},
            'location_id': str(location.id)
        }
    return data


async def event_description(event_id, events, state_data):
    category_name = state_data['category_name']
    cur_category = state_data['cur_category']

    about = events[event_id].about
    text_for_wrap = about if about is not None else 'Нет описания'
    wrapped_words = textwrap.wrap(text_for_wrap, 15)
    wrapped_description = ' '.join(wrapped_words[:10])
    wrapped_description = textwrap.fill(wrapped_description, 30)
    event_name = textwrap.fill(events[event_id].__getattribute__(cur_category['db']['attrs']['name']), 30)
    all_time = textwrap.fill(events[event_id].all_time, 30)

    default_descr = (f"✅ Название: {event_name}\n"
                     f"✒️ Жанр: {events[event_id].genre}\n"
                     f'🗒 Описание: '
                     f'{wrapped_description + "..."}\n')

    if category_name == 'movie':
        category_descr = (
            f"🗺 Страна: {events[event_id].country}\n"
            f"⏳ Время: {events[event_id].full_time_movie}\n"
            f'📅 Выбранная дата: {state_data.get("event_date")}\n'
            f'🍿 Кинотеатр: {state_data.get("location_name")}\n'
            f'🧾 Сеансы: {all_time}\n'
        )

    elif category_name == 'concert':
        category_descr = (
            f'📅 Дата: {events[event_id].date}\n'
            f'🗺 Место: {state_data.get("location_name")}\n'
            f'🧾 Время: {all_time}\n'
        )
    else:
        category_descr = ''

    return ''.join([default_descr, category_descr]), wrapped_words


# async def movie_description(movie_id, movies, state_data):
#     about = movies[movie_id].about
#     text_for_wrap = about if about is not None else 'Нет описания'
#     wrapped_words = textwrap.wrap(text_for_wrap, 15)
#     wrapped_description = ' '.join(wrapped_words[:10])
#     wrapped_description = textwrap.fill(wrapped_description, 30)
#     film_name = textwrap.fill(movies[movie_id].cinema_name, 30)
#     all_time = textwrap.fill(movies[movie_id].all_time, 30)
#
#     text = (f"✅ Название: {film_name}\n"
#             f"✒️ Жанр: {movies[movie_id].genre}\n"
#             f'🗒 Описание: '
#             f'{wrapped_description + "..."}\n'
#             f"🗺 Страна: {movies[movie_id].country}\n"
#             f"⏳ Время: {movies[movie_id].full_time_movie}\n"
#             f'📅 Выбранная дата: {state_data.get("event_date")}\n'
#             f'🍿 Кинотеатр: {state_data.get("location_name")}\n'
#             f'🧾 Сеансы: {all_time}\n')
#
#     return text, wrapped_words
