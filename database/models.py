from sqlalchemy import String, BigInteger, Integer, LargeBinary, DateTime, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Location(Base):
    __tablename__ = 'locations'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    city: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    address: Mapped[str] = mapped_column(String)


class LocationConcert(Base):
    __tablename__ = "locations_concerts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    city: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    address: Mapped[str] = mapped_column(String)


class LocationToFilm(Base):
    __tablename__ = 'locations_to_film'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    location_id: Mapped[str] = mapped_column(String)
    movie_id: Mapped[str] = mapped_column(String)
    data_value: Mapped[str] = mapped_column(String)


class LocationToConcert(Base):
    __tablename__ = "locations_to_concerts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    location_id: Mapped[str] = mapped_column(String)
    concert_id: Mapped[str] = mapped_column(String)
    data_value: Mapped[str] = mapped_column(String)


class LocationToTime(Base):
    __tablename__ = 'locations_to_time'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    location_to_film_id: Mapped[str] = mapped_column(String)
    price: Mapped[str] = mapped_column(String)
    time: Mapped[str] = mapped_column(String)


class LocationConcertToTime(Base):
    __tablename__ = "locations_concerts_to_time"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    location_to_concert_id: Mapped[str] = mapped_column(String)
    price: Mapped[str] = mapped_column(String)
    time: Mapped[str] = mapped_column(String)


class Category(Base):
    __tablename__ = 'Categories'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    category: Mapped[str] = mapped_column(String)


class Movie(Base):
    __tablename__ = 'movie'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cinema_name: Mapped[str] = mapped_column(String)
    title: Mapped[str] = mapped_column(String, nullable=True)
    genre: Mapped[str] = mapped_column(String)
    img: Mapped[str] = mapped_column(String)
    about: Mapped[str] = mapped_column(String)
    rate: Mapped[str] = mapped_column(String)
    child: Mapped[str] = mapped_column(String)
    full_time_movie: Mapped[str] = mapped_column(String)
    country: Mapped[str] = mapped_column(String)


class Concert(Base):
    __tablename__ = "concerts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String)
    genre: Mapped[str] = mapped_column(String)
    img: Mapped[str] = mapped_column(String)
    about: Mapped[str] = mapped_column(String)


class DelMsg(Base):
    __tablename__ = 'to_delete'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(BigInteger)
    message_id: Mapped[int] = mapped_column(Integer)
    user_tg_id: Mapped[int] = mapped_column(BigInteger)

    @staticmethod
    async def create_record(session, chat_id, message_id):
        create_an_entry = DelMsg(
            chat_id=chat_id,
            message_id=message_id
        )
        session.add(create_an_entry)
        session.commit()
        return create_an_entry

    @staticmethod
    async def get_all_records(session, chat_id):
        del_list = session.query(DelMsg).filter(DelMsg.chat_id == chat_id).all()
        return del_list

    @staticmethod
    async def del_record(session, id):
        record = session.query(DelMsg).filter(DelMsg.id == id).first()
        session.delete(record)
        return True


class User(Base):
    __tablename__ = 'users'

    id: Mapped[BigInteger] = mapped_column(BigInteger, primary_key=True)
    # user_id: Mapped[BigInteger] = mapped_column(BigInteger,nullable=False)
    username: Mapped[str] = mapped_column(String, nullable=True)
    name: Mapped[str] = mapped_column(String, nullable=True)
    surname: Mapped[str] = mapped_column(String, nullable=True)
    profile_type_legal: Mapped[str] = mapped_column(String, nullable=True)
    profile_type_individual: Mapped[str] = mapped_column(String, nullable=True)
    city_id: Mapped[int] = mapped_column(Integer, nullable=True)
    country: Mapped[str] = mapped_column(String, nullable=True)
    photo_id: Mapped[LargeBinary] = mapped_column(LargeBinary, nullable=True)
    contact: Mapped[str] = mapped_column(String, nullable=True)
    updated_profile_type: Mapped[str] = mapped_column(String, nullable=True)
    city_name: Mapped[str] = mapped_column(String, nullable=True)


class Ad(Base):
    __tablename__ = 'ads'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String, nullable=True)
    photo_url: Mapped[LargeBinary] = mapped_column(LargeBinary, nullable=True)
    description: Mapped[str] = mapped_column(String, nullable=True)
    date: Mapped[DateTime] = mapped_column(DateTime, nullable=True)
    cost: Mapped[str] = mapped_column(String, nullable=True)
    location: Mapped[str] = mapped_column(String, nullable=True)
    category: Mapped[str] = mapped_column(String, nullable=True)  # Add this line to define the category column
    status: Mapped[bool] = mapped_column(Boolean, default=False)


class City(Base):
    __tablename__ = 'citys'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)


class Activity(Base):
    __tablename__ = 'activities'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)


class UserAds(Base):
    __tablename__ = 'user_ads'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ads_month: Mapped[str] = mapped_column(Integer, default=3)
    ads_publish: Mapped[str] = mapped_column(Integer, default=2)


class Heap(Base):
    __tablename__ = 'heap'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String)
    value: Mapped[str] = mapped_column(String)

    @staticmethod
    async def get_data(session, name):
        data = session.query(Heap).filter_by(name=str(name)).first()
        if data:
            return data
        else:
            new_data = Heap(name=str(name), value="default value")
            session.add(new_data)
            session.commit()
            return new_data