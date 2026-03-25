import asyncio
import logging
from typing import Any, Iterable

from sqlalchemy import Select, Column, update
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import Query
from sqlalchemy.sql.ddl import DropTable

from database.models import Base

logger = logging.getLogger('DataBase')


class BaseInterface:
    def __init__(self, db_url: str):
        """
        Класс-интерфейс для работы с БД. Держит сессию и предоставляет методы для работы с БД.

        :param db_url: Путь к БД формата: "database+driver://name:password@host/db_name"
        self.base базовый класс моделей с которыми будете работать.
        В аттрибут self.locks пишем классы моделей и указываем блокировку, например {Model: asincio.Lock(), ...}
        """
        self.engine = create_async_engine(db_url, pool_timeout=60, pool_size=300, max_overflow=100)
        self.async_ses = async_sessionmaker(bind=self.engine, class_=AsyncSession, expire_on_commit=False)
        self.base = Base
        self.locks = {}

    async def initial(self):
        """
        Метод иницилизирует соеденение с БД.
        :return:
        """
        async with self.engine.begin() as conn:
            await conn.run_sync(self.base.metadata.create_all)

    async def _drop_all(self):
        """
        Метод для удаления всех таблиц текущей БД.
        :return:
        """
        async with self.engine.begin() as conn:
            await conn.run_sync(self.base.metadata.drop_all)

    async def del_has_rows(self, rows_object):
        async with self.async_ses() as session:
            for rec in rows_object:
                await session.delete(rec)
            # await session.delete(records)
            await session.commit()

    async def delete_rows(self, model: Any, **filter_by):
        async with self.async_ses() as session:
            records = await session.execute(Query(model).filter_by(**filter_by))
            res = records.scalars()
            if res:
                try:
                    for rec in res:
                        await session.delete(rec)
                    # await session.delete(records)
                    await session.commit()
                    return True
                except Exception:
                    pass


    async def get_all_set(self, table_model, field) -> set:
        """
        Метод принимает класс модели и название поля,
        и возвращает множество всех полученных значений.
        :param table_model: Класс модели
        :param field: Название поля
        :return: set
        """
        async with self.async_ses() as session:
            rows = await session.execute(Select(table_model.__table__.c[field]))
            return {row for row in rows.scalars()}

    async def drop_tables(self, table_models: Iterable):
        """
        Метод принимает коллекцию классов моделей и удаляет данные таблицы из БД.
        :param table_models:
        :return:
        """
        async with self.async_ses() as session:
            for table in table_models:
                await session.execute(DropTable(table.__table__))
                logger.info(f'{table.__tablename__} is dropped')
            await session.commit()

    async def _add_row(self, model: Any, **kwargs):
        """
        Метод принимает класс модели и поля со значениями,
        и создает в таблице данной модели запись с переданными аргументами.
        :param model: Класс модели
        :param kwargs: Поля и их значения
        :return:
        """

        async with self.async_ses() as session:
            async with self.locks.get(model, asyncio.Lock()):
                row = model(**kwargs)
                session.add(row)
                try:
                    await session.commit()
                    return row
                except Exception as ex:
                    logger.warning(f'FILED ADD ROW, {model.__name__}, {kwargs=}')
                    return

    async def get_field(self, model: Any, field_to_return: str, **filter_by):
        async with self.async_ses() as session:
            row = await session.execute(Select(model, Column(field_to_return)).filter_by(**filter_by))
            res = row.fetchone()
            if res:
                return res[1]

    async def get_row(self, model: Any, to_many=False, order_by='id', filter=None, **kwargs):
        """
        Метод принимает класс модели и имена полей со значениями,
        и если такая строка есть в БД - возвращает ее.
        :param to_many: Флаг для возврата одного или нескольких значений
        :param model: Класс модели
        :param kwargs: Поля и их значения
        :return:
        """
        async with self.async_ses() as session:
            # async with self.locks.get(model, asyncio.Lock()):
                if filter:
                    row = await session.execute(Query(model).filter_by(**kwargs).filter(filter['filter']).order_by(order_by))
                else:
                    row = await session.execute(Query(model).filter_by(**kwargs).order_by(order_by))
                if to_many:
                    res = [*row.scalars()]
                else:
                    res = row.scalar()
                if res:
                    return res

    async def get_or_create_row(self, model: Any, filter_by=None, **kwargs):
        """
        Метод находит в БД запись, и возвращает ее. Если записи нет - создает и возвращает.
        :param model: Класс модели
        :param filter_by: Параметры для поиска записи. По умолчанию поиск идет по **kwargs
        :param kwargs: Поля и их значения
        :return:
        """
        if not filter_by:
            filter_by = kwargs

        async with self.async_ses() as session:
            # async with self.locks.get(model, asyncio.Lock()):
                row = await session.execute(Query(model).filter_by(**filter_by))
                res = row.scalar()
                if res is None:
                    res = model(**kwargs)
                    session.add(res)
                    try:
                        await session.commit()
                    except Exception as ex:
                        logger.warning(f'COMMIT FAILED: {model.__name__}, {kwargs=}')
                        # print(ex)
                return res

    async def update_row(self, model, filter_by=None, **kwargs):
        if not filter_by:
            filter_by = kwargs

        async with self.async_ses() as session:
            # async with self.locks.get(model, asyncio.Lock()):
                row = await session.execute(update(model).filter_by(**filter_by).values(**kwargs))

                try:
                    await session.commit()
                except Exception:
                    print(f'failed update {model.__tablename__}')
                # row = await session.execute(Query(model).filter_by(**filter_by))
                # res = row.scalar()
                # if res:


    async def write(self, model, filter_by=None, **kwargs):
        return await self.get_or_create_row(
            model,
            filter_by,
            **kwargs
        )

async def main():
    db_url = "postgresql+asyncpg://aziz:1234@localhost/new_ads"
    db = BaseInterface(db_url)
    # await db.drop_tables([Concert])
    # await db._drop_all()
    # await db.initial()
    # x = await db.get_row(City, to_many=True)
    # print([c.name for c in x])

if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())