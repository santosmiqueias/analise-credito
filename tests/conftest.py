import os

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

import fakeredis
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from banco import Base, obter_sessao
from cache import obter_redis
from criar_banco import popular_historicos
from main import app
from eventos import obter_publicador

engine_de_teste = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
SessaoDeTeste = sessionmaker(bind=engine_de_teste)
redis_de_teste = fakeredis.FakeRedis(decode_responses=True)


@pytest.fixture(autouse=True)
def banco_limpo():
    Base.metadata.create_all(engine_de_teste)
    with SessaoDeTeste() as sessao:
        popular_historicos(sessao)
    redis_de_teste.flushall()
    yield
    Base.metadata.drop_all(engine_de_teste)


def obter_sessao_de_teste():
    with SessaoDeTeste() as sessao:
        yield sessao

def obter_redis_de_teste():
    return redis_de_teste

class PublicadorDeTeste:
    def __init__(self):
        self.eventos = []

    def publicar(self, topico, chave, evento):
        self.eventos.append((topico, chave, evento))

@pytest.fixture
def publicador():
    return PublicadorDeTeste()


@pytest.fixture
def redis():
    return redis_de_teste


@pytest.fixture
def sessao():
    with SessaoDeTeste() as sessao:
        yield sessao


@pytest.fixture
def client(publicador):
    app.dependency_overrides[obter_sessao] = obter_sessao_de_teste
    app.dependency_overrides[obter_redis] = obter_redis_de_teste
    app.dependency_overrides[obter_publicador] = lambda: publicador
    yield TestClient(app)
    app.dependency_overrides.clear()