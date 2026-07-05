"""API-эндпоинты для управления бронированиями."""

from fastapi import APIRouter, HTTPException, status
from fastapi_cache.decorator import cache

from src.api.dependencies import DBDep, UserIdDep
from src.exeptions import AllRoomsAreBookedException, ObjectNotFoundException
from src.schemas.bookings import Booking, BookingCreate, BookingCreateRequest
from src.schemas.common import ErrorResponse, StatusResponse
from src.schemas.hotels import Hotel
from src.schemas.rooms import Room

router = APIRouter(prefix="/bookings", tags=["Бронирования"])


class CreateBookingResponse(StatusResponse):
	"""Ответ на успешное создание бронирования."""

	created_booking: Booking


@router.post(
	"",
	summary="Создание бронирования",
	description=(
		"Создаёт бронирование для текущего пользователя. "
		"Проверяет существование номера, доступность на период и валидность диапазона дат."
	),
	response_model=CreateBookingResponse,
	responses={
		status.HTTP_400_BAD_REQUEST: {
			"model": ErrorResponse,
			"description": "Номер не найден.",
		},
		status.HTTP_409_CONFLICT: {
			"model": ErrorResponse,
			"description": "Нет свободных номеров на выбранный период.",
		},
	},
)
async def create_booking(
	user_id: UserIdDep,
	db: DBDep,
	booking_in: BookingCreateRequest,
):
	"""Создаёт бронирование пользователя с бизнес-валидацией входных данных."""

	try:
		room: Room = await db.rooms.read_one(id=booking_in.room_id)
	except ObjectNotFoundException:
		raise HTTPException(status_code=400, detail="Номер не найден")
	hotel: Hotel = await db.hotels.read_one(id=room.hotel_id)
	booking_data = BookingCreate(
		user_id=user_id,
		price=room.price,
		**booking_in.model_dump(),
	)
	try:
		booking = await db.bookings.add_booking(booking_data, hotel_id=hotel.id)
	except AllRoomsAreBookedException as ex:
		raise HTTPException(status_code=409, detail=ex.detail)
	await db.commit()
	return CreateBookingResponse(created_booking=booking)


@router.get(
	"",
	summary="Получение списка всех бронирований для администрирования",
	description="Возвращает список всех бронирований.",
	response_model=list[Booking],
)
@cache(expire=30)
async def read_bookings(db: DBDep):
	"""Возвращает список всех бронирований."""

	return await db.bookings.read_all()


@router.get(
	"/me",
	summary="Получение списка всех бронирований текущего пользователя",
	description="Инициализирует пользователя и возвращает список его бронирований.",
	response_model=list[Booking],
)
@cache(expire=30)
async def read_user_bookings(
	db: DBDep,
	user_id: UserIdDep,
):
	"""Возвращает список всех бронирований текущего пользователя."""

	return await db.bookings.read_filtered(user_id=user_id)


@router.delete(
	"",
	summary="Удаление бронирования",
	description="Удаляет бронирование по booking_id.",
	response_model=StatusResponse,
	responses={
		status.HTTP_404_NOT_FOUND: {
			"model": ErrorResponse,
			"description": "Бронирование не найдено.",
		}
	},
)
async def delete_bookings(
	user_id: UserIdDep,
	db: DBDep,
	booking_id: int,
):
	"""Удаляет бронирование по идентификатору."""
	booking = await db.bookings.read_one_or_none(id=booking_id, user_id=user_id)
	if booking is None:
		raise HTTPException(status_code=404, detail="Бронирование не найдено")
	await db.bookings.delete(id=booking_id, user_id=user_id)
	await db.commit()
	return StatusResponse()
