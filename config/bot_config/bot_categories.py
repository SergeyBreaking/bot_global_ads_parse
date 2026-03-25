from database.models import Location, LocationConcert, LocationToFilm, LocationToConcert, LocationToTime, \
    LocationConcertToTime, Movie, Concert
# from utils.get_movies_to_date import movie_description, concert_description

category = {
    'movie': {
        'db': {
            'event': Movie,
            'location': Location,
            'location_to': LocationToFilm,
            'loc_to_time': LocationToTime,
            'attrs': {
                'event_id': 'movie_id',
                'name': 'cinema_name'
            }
        },
        'change_location': 'Выберите кинотеатр',
        'sorry': 'Извините кинотеатров нет в вашем городе',
        'change_date': True,
        'no_events': "К сожалению кино на данную дату нет",
        # 'description': movie_description,
        'sub_name': 'film',
    },
    'concert': {
        'db': {
            'event': Concert,
            'location': LocationConcert,
            'location_to': LocationToConcert,
            'loc_to_time': LocationConcertToTime,
            'attrs': {
                'event_id': 'concert_id',
                'name': 'name'
            }
        },
        'change_location': 'Выберите локацию',
        'sorry': 'Извините концертов нет в вашем городе',
        'change_date': False,
        'no_events': "К сожалению концертов в ближайшее время нет",
        # 'description': concert_description,
        'sub_name': 'concert',
    }
}
