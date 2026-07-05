from src.schemas.hotels import HotelCreate


async def test_create_hotel(db):
	hotel_data = HotelCreate(title="Hotel 5 stars", location="Dubai")
	await db.hotels.create(hotel_data)
	await db.commit()
