import redis.asyncio as redis

from src.config import config

redis_client = redis.from_url(config.redis_config.REDIS_URL, decode_responses=True)
