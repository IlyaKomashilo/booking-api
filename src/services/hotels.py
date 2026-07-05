from datetime import date

from fastapi import Depends, Query

from src.api.dependencies import PaginationDep
from src.exeptions import check_date_to_after_date_from
from src.schemas.hotels import HotelFilter, HotelCreate
from src.services.base import BaseService


class HotelService(BaseService):
	async def read_hotels(
		self,
		pagination: PaginationDep,
		hotel_in: HotelFilter = Depends(),
		date_from: date = Query(),
		date_to: date = Query(),
	):
		check_date_to_after_date_from(date_from, date_to)
		per_page = pagination.per_page or 5
		return await self.db.hotels.read_filtered_by_time(
			date_from=date_from,
			date_to=date_to,
			location=hotel_in.location,
			title=hotel_in.title,
			limit=per_page,
			offset=per_page * (pagination.page - 1),
		)

	async def read_hotel(self, hotel_id: int):
		return await self.db.hotels.read_one(id=hotel_id)

	async def create_hotel(self, hotel_in: HotelCreate):
		hotel = await self.db.hotels.create(hotel_in)
		await self.db.commit()
		return hotel
