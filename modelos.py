from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from cpf import cpf_valido, limpar_cpf
from regras import Decisao


class PedidoCredito(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cpf: str = Field(examples=["123.456.789-09"])
    renda_mensal: Decimal = Field(gt=0, le=1_000_000, decimal_places=2, examples=[4500])
    valor_solicitado: Decimal = Field(ge=100, le=100_000, decimal_places=2, examples=[10000])
    parcelas: int = Field(ge=1, le=48, examples=[12])

    @field_validator("cpf")
    @classmethod
    def validar_cpf(cls, valor):
        cpf = limpar_cpf(valor)
        if not cpf_valido(cpf):
            raise ValueError("CPF inválido")
        return cpf


class ResultadoAnalise(BaseModel):
    id: int
    decisao: Decisao
    cpf: str
    valor_solicitado: Decimal
    parcelas: int
    valor_parcela: Decimal
    comprometimento: Decimal
    motivos: list[str]