from aiogram.dispatcher.filters.state import State, StatesGroup


class States(StatesGroup):

    #
    # # view_announcements
    # create_ad_title = State()
    # create_ad_category = State()
    # create_ad_photo = State()
    # create_ad_description = State()
    # create_ad_date = State()
    # create_ad_datetime = State()
    # create_ad_cost = State()
    # create_ad_location = State()
    # create_ad_date_id = State()
    #
    # # change_location
    # change_location_city = State()
    # create_ad_location_id_state = State()
    #
    #
    #
    # # view_ad
    # view_ad_location = State()
    # view_ad_id = State()
    # view_category = State()
    #
    # # edit_announcements
    # edit_ad_title = State()
    # edit_ad_category = State()
    # edit_ad_photo = State()
    # edit_ad_description = State()
    # edit_ad_date = State()
    # edit_ad_datetime = State()
    # edit_ad_cost = State()
    # edit_ad_location = State()
################################################
    # movie
    change_location_city = State()
    change_location_name = State()
    category_pages = State()
    change_date = State()

    cinema_name = State()
    cinema_date = State()

    # change_category
    start_current_category = State()
    edit_profile = State()

    view_other_ad = State()

    # edit_profile
    edit_name = State()
    edit_photo = State()
    # edit_city = edit_profile
    edit_contact = State()

    ad_menu = State()
    add_ad = State()
    ad_title = State()
    ad_photo = State()
    ad_description = State()
    ad_date = State()
    ad_datetime = State()
    ad_location = State()
    ad_cost = State()
    delete_my_announcement = State()
