from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

TAXA_JUROS_MENSAL = Decimal("0.025")
RENDA_MINIMA = Decimal("1500")
SCORE_MINIMO = 500
SCORE_BOM = 700
COMPROMETIMENTO_MAXIMO = Decimal("0.30")

CENTAVO = Decimal("0.01")


class Decisao(StrEnum):
    APROVADO = "APROVADO"
    REPROVADO = "REPROVADO"
    EM_ANALISE = "EM_ANALISE"


@dataclass(frozen=True)
class Historico:
    score: int
    dividas_em_atraso: int


@dataclass(frozen=True)
class Resultado:
    decisao: Decisao
    comprometimento: Decimal
    motivos: list[str] = field(default_factory=list)


def calcular_parcela(valor, parcelas, taxa=TAXA_JUROS_MENSAL):
    fator = (1 + taxa) ** parcelas
    parcela = valor * taxa * fator / (fator - 1)
    return parcela.quantize(CENTAVO, rounding=ROUND_HALF_UP)


def calcular_comprometimento(valor_parcela, renda):
    return (valor_parcela / renda).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def decidir(renda, valor_parcela, historico):
    comprometimento = calcular_comprometimento(valor_parcela, renda)
    reprovacoes = []
    analises = []

    if renda < RENDA_MINIMA:
        reprovacoes.append("Renda abaixo do mínimo de R$ 1.500,00")
    if valor_parcela > renda * COMPROMETIMENTO_MAXIMO:
        reprovacoes.append("Parcela compromete mais de 30% da renda")

    if historico is None:
        analises.append("CPF sem histórico de crédito")
    else:
        if historico.dividas_em_atraso > 0:
            reprovacoes.append("Possui dívidas em atraso")
        if historico.score < SCORE_MINIMO:
            reprovacoes.append("Score abaixo do mínimo")
        elif historico.score < SCORE_BOM:
            analises.append("Score intermediário: precisa de análise manual")

    if reprovacoes:
        return Resultado(Decisao.REPROVADO, comprometimento, reprovacoes)
    if analises:
        return Resultado(Decisao.EM_ANALISE, comprometimento, analises)
    return Resultado(Decisao.APROVADO, comprometimento)