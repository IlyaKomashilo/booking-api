import pytest


@pytest.mark.parametrize(
	"room_id, date_from, date_to, status_code",
	[
		(1, "2026-09-09", "2026-09-10", 200),
		(1, "2026-09-09", "2026-09-10", 200),
		(1, "2026-09-09", "2026-09-10", 200),
		(1, "2026-09-09", "2026-09-10", 200),
		(1, "2026-09-09", "2026-09-10", 200),
		(1, "2026-09-09", "2026-09-10", 409),
	],
)
async def test_create_booking(room_id, date_from, date_to, status_code, db, authenticated_ac):
	# room_id = (await db.rooms.read_all())[0].id
	response = await authenticated_ac.post(
		"/bookings",
		json={
			"room_id": room_id,
			"date_from": date_from,
			"date_to": date_to,
		},
	)
	assert response.status_code == status_code
	if status_code == 200:
		res = response.json()
		assert isinstance(res, dict)
		assert res["status"] == "OK"
		assert "created_booking" in res


@pytest.fixture(scope="module")
async def delete_all_bookings(db_for_module):
	await db_for_module.bookings.delete()
	await db_for_module.commit()


@pytest.mark.parametrize(
	"room_id, date_from, date_to, booked_rooms",
	[
		(1, "2024-08-01", "2024-09-10", 1),
		(1, "2024-08-02", "2024-09-10", 2),
		(1, "2024-08-03", "2024-09-10", 3),
	],
)
async def test_add_and_get_my_bookings(
	room_id,
	date_from,
	date_to,
	booked_rooms,
	delete_all_bookings,
	authenticated_ac,
):
	response = await authenticated_ac.post(
		"/bookings",
		json={
			"room_id": room_id,
			"date_from": date_from,
			"date_to": date_to,
		},
	)
	assert response.status_code == 200

	response_my_bookings = await authenticated_ac.get("/bookings/me")
	assert response_my_bookings.status_code == 200
	assert len(response_my_bookings.json()) == booked_rooms
