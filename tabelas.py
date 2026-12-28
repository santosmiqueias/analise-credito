from datetime import datetime
from decimal import Decimal

from sqlalchemy import JSON, DateTime, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from banco import Base


class HistoricoCredito(Base):
    __tablename__ = "historicos_credito"

    cpf: Mapped[str] = mapped_column(String(11), primary_key=True)
    score: Mapped[int]
    dividas_em_atraso: Mapped[int]


class Analise(Base):
    __tablename__ = "analises"

    id: Mapped[int] = mapped_column(primary_key=True)
    cpf: Mapped[str] = mapped_column(String(11), index=True)
    renda_mensal: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    valor_solicitado: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    parcelas: Mapped[int]
    valor_parcela: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    comprometimento: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    decisao: Mapped[str] = mapped_column(String(20))
    motivos: Mapped[list[str]] = mapped_column(JSON)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())