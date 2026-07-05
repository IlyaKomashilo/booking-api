from datetime import date

from fastapi import APIRouter, Body, Depends, Query
from fastapi_cache.decorator import cache

from src.api.dependencies import PaginationDep, DBDep
from src.exeptions import ObjectNotFoundException, HotelNotFoundHTTPException
from src.schemas.hotels import HotelCreate, HotelFilter
from src.services.hotels import HotelService

router = APIRouter(prefix="/hotels", tags=["Отели"])

HOTEL_EXAMPLES = {
	"1": {
		"summary": "Atlantis The Palm (Dubai)",
		"value": {
			"title": "Atlantis The Palm",
			"location": "Crescent Rd, The Palm Jumeirah, Dubai, United Arab Emirates",
		},
	},
	"2": {
		"summary": "Burj Al Arab Jumeirah (Dubai)",
		"value": {
			"title": "Burj Al Arab Jumeirah",
			"location": "Jumeirah St, Umm Suqeim 3, Dubai, United Arab Emirates",
		},
	},
	"3": {
		"summary": "The Ritz-Carlton, Moscow (Moscow)",
		"value": {
			"title": "The Ritz-Carlton, Moscow",
			"location": "Tverskaya St, 3, Moscow, Russia",
		},
	},
	"4": {
		"summary": "Hotel Arts Barcelona (Barcelona)",
		"value": {
			"title": "Hotel Arts Barcelona",
			"location": "Carrer de la Marina, 19-21, 08005 Barcelona, Spain",
		},
	},
	"5": {
		"summary": "The Savoy (London)",
		"value": {
			"title": "The Savoy",
			"location": "Strand, London WC2R 0EZ, United Kingdom",
		},
	},
}

HOTEL_PATCH_EXAMPLES = {
	"1": {
		"summary": "Обновить только название",
		"value": {"title": "Atlantis The Palm Resort"},
	},
	"2": {
		"summary": "Обновить только локацию",
		"value": {"location": "Palm Jumeirah, Dubai, UAE"},
	},
	"3": {
		"summary": "Обновить оба поля",
		"value": {
			"title": "The Ritz-Carlton Moscow",
			"location": "Tverskaya Street, Moscow, Russia",
		},
	},
	"4": {
		"summary": "Новый городской отель",
		"value": {"title": "City Lights Hotel", "location": "Berlin, Germany"},
	},
	"5": {
		"summary": "Новый курортный объект",
		"value": {"title": "Laguna Bay Resort", "location": "Phuket, Thailand"},
	},
}


@router.post(
	"",
	summary="Создание отеля",
	description="Создаёт отель и возвращает созданную сущность.",
	response_description="Статус и данные созданного отеля.",
)
async def create_hotel(db: DBDep, hotel_in: HotelCreate = Body(openapi_examples=HOTEL_EXAMPLES)):
	hotel = await HotelService(db).create_hotel(hotel_in)
	return {"status": "OK", "created_hotel": hotel}


@router.get(
	"",
	summary="Список отелей",
	description="Возвращает список отелей с фильтрацией по title/location (подстрока,без учёта регистра) и пагинацией.",
	response_description="Список отелей, удовлетворяющих фильтрам.",
)
@cache(expire=30)
async def read_hotels(
	pagination: PaginationDep,
	db: DBDep,
	hotel_in: HotelFilter = Depends(),
	date_from: date = Query(),
	date_to: date = Query(),
):
	return await HotelService(db).read_hotels(
		pagination,
		hotel_in,
		date_from,
		date_to,
	)


@router.get(
	"/{hotel_id}",
	summary="Просмотр отеля",
	description="Возвращает отель по его идентификатору hotel_id.",
	response_description="Данные отеля или null, если отель не найден.",
)
@cache(expire=30)
async def read_hotel(hotel_id: int, db: DBDep):
	try:
		return await HotelService(db).read_hotel(hotel_id)
	except ObjectNotFoundException:
		raise HotelNotFoundHTTPException


@router.put(
	"/{hotel_id}",
	summary="Полная замена отеля",
	description="Полностью заменяет изменяемые поля отеля по идентификатору.",
	response_description="Подтверждение успешного полного обновления.",
)
async def replace_hotel(
	hotel_id: int,
	db: DBDep,
	hotel_in: HotelCreate = Body(openapi_examples=HOTEL_EXAMPLES),
):
	await db.hotels.update(hotel_in, id=hotel_id)
	await db.commit()
	return {"status": "OK"}


@router.patch(
	"/{hotel_id}",
	summary="Частичное обновление отеля",
	description="Обновляет только переданные поля отеля по идентификатору.",
	response_description="Подтверждение успешного частичного обновления.",
)
async def patch_hotel(
	hotel_id: int,
	db: DBDep,
	hotel_in: HotelFilter = Body(openapi_examples=HOTEL_PATCH_EXAMPLES),
):
	await db.hotels.update(hotel_in, is_patch=True, id=hotel_id)
	await db.commit()
	return {"status": "OK"}


@router.delete(
	"/{hotel_id}",
	summary="Удаление отеля",
	description="Удаляет отель по идентификатору.",
	response_description="Подтверждение успешного удаления отеля.",
)
async def delete_hotel(hotel_id: int, db: DBDep):
	await db.hotels.delete(id=hotel_id)
	await db.commit()
	return {"status": "OK"}
