import pytest

from src.services.auth import AuthService

pytestmark = pytest.mark.usefixtures("setup_database")


def test_decode_and_encode_access_token():
	data = {"user_id": 1}
	jwt_token = AuthService.create_access_token(data)
	assert jwt_token
	assert isinstance(jwt_token, str)

	payload = AuthService.decode_token(jwt_token)
	assert payload
	assert payload["user_id"] == data["user_id"]
