import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from banco import Base, obter_sessao
from criar_banco import popular_historicos
from main import app

engine_de_teste = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
SessaoDeTeste = sessionmaker(bind=engine_de_teste)


@pytest.fixture(autouse=True)
def banco_limpo():
    Base.metadata.create_all(engine_de_teste)
    with SessaoDeTeste() as sessao:
        popular_historicos(sessao)
    yield
    Base.metadata.drop_all(engine_de_teste)


def obter_sessao_de_teste():
    with SessaoDeTeste() as sessao:
        yield sessao


@pytest.fixture
def client():
    app.dependency_overrides[obter_sessao] = obter_sessao_de_teste
    yield TestClient(app)
    app.dependency_overrides.clear()