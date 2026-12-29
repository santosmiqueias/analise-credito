from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config import ler_obrigatoria

URL_DO_BANCO = ler_obrigatoria("DATABASE_URL")

engine = create_engine(URL_DO_BANCO)
SessaoLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def obter_sessao():
    with SessaoLocal() as sessao:
        yield sessao