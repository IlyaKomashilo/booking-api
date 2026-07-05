import logging
import redis.asyncio as redis


class RedisManager:
	_redis: redis.Redis | None

	def __init__(self, host: str, port: int):
		self.host = host
		self.port = port
		self._redis = None

	@property
	def redis(self) -> redis.Redis:
		if self._redis is None:
			raise RuntimeError("Redis client is not connected")
		return self._redis

	async def connect(self) -> None:
		logging.info(f"Начинается подключение к Redis. Host={self.host}, port={self.port}")
		self._redis = redis.Redis(host=self.host, port=self.port)
		await self._redis.ping()
		logging.info(f"Redis успешно подключён. Host={self.host}, port={self.port}")

	async def set(self, key: str, value: str, expire: int | None = None):
		if expire:
			await self.redis.set(key, value, ex=expire)
		else:
			await self.redis.set(key, value)

	async def get(self, key: str):
		return await self.redis.get(key)

	async def delete(self, key: str):
		await self.redis.delete(key)

	async def close(self):
		if self._redis:
			await self._redis.close()
			self._redis = None
