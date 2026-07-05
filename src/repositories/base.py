import logging
from typing import Any, Sequence

from asyncpg import UniqueViolationError
from pydantic import BaseModel
from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import NoResultFound, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import Base
from src.exeptions import ObjectAlreadyExistsException, ObjectNotFoundException
from src.repositories.mappers.base import DataMapper


class BaseRepository:
	"""Базовый репозиторий с типовыми CRUD-операциями."""

	model: type[Base]
	mapper: type[DataMapper]
	session: AsyncSession

	def __init__(self, session: AsyncSession):
		self.session = session

	async def create(self, data: BaseModel) -> BaseModel | Any:
		try:
			add_data_stmt = insert(self.model).values(**data.model_dump()).returning(self.model)
			result = await self.session.execute(add_data_stmt)
			model = result.scalars().one()
			return self.mapper.map_to_domain_entity(model)
		except IntegrityError as ex:
			if isinstance(ex.orig.__cause__, UniqueViolationError):
				raise ObjectAlreadyExistsException from ex
			else:
				logging.error("Незнакомая ошибка")
				raise ex

	async def add_bulk(self, data: Sequence[BaseModel]):
		add_data_stmt = insert(self.model).values([item.model_dump() for item in data])
		await self.session.execute(add_data_stmt)

	async def read_filtered(self, *filter, **filter_by) -> list[BaseModel | Any]:
		query = select(self.model).filter(*filter).filter_by(**filter_by)
		result = await self.session.execute(query)
		return [self.mapper.map_to_domain_entity(model) for model in result.scalars().all()]

	async def read_all(self, *args, **kwargs) -> list[BaseModel | Any]:
		return await self.read_filtered()

	async def read_one_or_none(self, **filter_by) -> BaseModel | None | Any:
		query = select(self.model).filter_by(**filter_by)
		result = await self.session.execute(query)
		model = result.scalars().one_or_none()
		if model is None:
			return None
		return self.mapper.map_to_domain_entity(model)

	async def read_one(self, **filter_by) -> BaseModel:
		query = select(self.model).filter_by(**filter_by)
		result = await self.session.execute(query)
		try:
			model = result.scalar_one()
		except NoResultFound:
			raise ObjectNotFoundException
		return self.mapper.map_to_domain_entity(model)

	async def update(self, data: BaseModel, is_patch: bool = False, **filter_by) -> None:
		edit_data_stmt = (
			update(self.model)
			.filter_by(**filter_by)
			.values(**data.model_dump(exclude_unset=is_patch))
		)
		await self.session.execute(edit_data_stmt)

	async def delete(self, **filter_by) -> None:
		delete_data_stmt = delete(self.model).filter_by(**filter_by)
		await self.session.execute(delete_data_stmt)
