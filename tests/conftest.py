# ruff: noqa: E402
import json
from unittest import mock

mock.patch("fastapi_cache.decorator.cache", lambda *args, **kwargs: lambda f: f).start()

import pytest
from httpx import AsyncClient, ASGITransport
from src.config import settings
from src.database import Base, engine_null_pool, async_session_maker_null_pool
from src.main import app
import src.models  # noqa: F401
from src.schemas.hotels import HotelCreate
from src.schemas.rooms import RoomCreate
from src.utils.db_manager import DBManager


@pytest.fixture(scope="function")
async def db() -> DBManager:
	async with DBManager(session_factory=async_session_maker_null_pool) as db:
		yield db


@pytest.fixture(scope="module")
async def db_for_module() -> DBManager:
	async with DBManager(session_factory=async_session_maker_null_pool) as db:
		yield db


@pytest.fixture(scope="session", autouse=True)
async def setup_database():
	if settings.MODE != "TEST":
		pytest.skip("Для интеграционных тестов требуется MODE=TEST")

	async with engine_null_pool.begin() as conn:
		await conn.run_sync(Base.metadata.drop_all)
		await conn.run_sync(Base.metadata.create_all)

	with open("tests/mock_hotels.json", encoding="utf-8") as file_hotels:
		hotels = json.load(file_hotels)
	with open("tests/mock_rooms.json", encoding="utf-8") as file_rooms:
		rooms = json.load(file_rooms)
	hotels = [HotelCreate.model_validate(hotel) for hotel in hotels]
	rooms = [RoomCreate.model_validate(room) for room in rooms]
	async with DBManager(session_factory=async_session_maker_null_pool) as db_:
		await db_.hotels.add_bulk(hotels)
		await db_.rooms.add_bulk(rooms)
		await db_.commit()
	yield


@pytest.fixture(scope="session")
async def ac() -> AsyncClient:
	async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
		yield ac


@pytest.fixture(scope="session", autouse=True)
async def register_user(ac, setup_database):
	await ac.post(
		"/auth/register",
		json={"email": "testmailuser@gmail.com", "password": "qwerty11"},
	)


@pytest.fixture(scope="session")
async def authenticated_ac(register_user, ac):
	await ac.post(
		url="/auth/login",
		json={"email": "testmailuser@gmail.com", "password": "qwerty11"},
	)
	assert ac.cookies["access_token"]
	yield ac
