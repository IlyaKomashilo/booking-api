async def test_read_hotels(ac):
	resp = await ac.get("/hotels", params={"date_from": "2026-09-08", "date_to": "2026-09-09"})
	assert resp.status_code == 200
