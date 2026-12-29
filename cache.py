from redis import Redis

from config import ler_obrigatoria

URL_DO_REDIS = ler_obrigatoria("REDIS_URL")

cliente_redis = Redis.from_url(URL_DO_REDIS, decode_responses=True)


def obter_redis():
    return cliente_redis