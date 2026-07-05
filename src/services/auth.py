from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from passlib.context import CryptContext
import jwt

from src.config import settings
from src.services.base import BaseService


class AuthService(BaseService):
	pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

	@staticmethod
	def create_access_token(data: dict) -> str:
		to_encode = data.copy()
		expire = datetime.now(timezone.utc) + timedelta(
			minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
		)
		to_encode |= {"exp": expire}
		encoded_jwt = jwt.encode(
			to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
		)
		return encoded_jwt

	def hash_password(self, password: str) -> str:
		return self.pwd_context.hash(password)

	def verify_password(self, plain_password: str, hashed_password: str) -> bool:
		return self.pwd_context.verify(plain_password, hashed_password)

	@staticmethod
	def decode_token(token: str) -> dict:
		try:
			return jwt.decode(
				token,
				settings.JWT_SECRET_KEY,
				algorithms=[settings.JWT_ALGORITHM],
			)
		except jwt.exceptions.ExpiredSignatureError:
			raise HTTPException(status_code=401, detail="Срок действия токена истек")
		except jwt.exceptions.InvalidTokenError:
			raise HTTPException(status_code=401, detail="Неверный токен")
