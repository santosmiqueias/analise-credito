import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

URL_DO_BANCO = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://localhost/analise_credito",
)

engine = create_engine(URL_DO_BANCO)
SessaoLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def obter_sessao():
    with SessaoLocal() as sessao:
        yield sessao