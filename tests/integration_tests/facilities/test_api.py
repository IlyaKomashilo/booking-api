async def test_post_facility(ac):
	facility_tittle = "holodos"
	resp = await ac.post(url="/facilities", json={"title": facility_tittle})
	res = resp.json()
	assert resp.status_code == 200
	assert isinstance(res, dict)
	assert res["created_facility"]["title"] == facility_tittle
	assert "created_facility" in res


async def test_get_facilities(ac):
	resp = await ac.get(url="/facilities")
	assert resp
	assert resp.status_code == 200
	assert isinstance(resp.json(), list)
