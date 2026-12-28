import os

from redis import Redis

URL_DO_REDIS = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

cliente_redis = Redis.from_url(URL_DO_REDIS, decode_responses=True)


def obter_redis():
    return cliente_redis