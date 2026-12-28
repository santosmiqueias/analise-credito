from decimal import Decimal

import pytest

from regras import Decisao, Historico, calcular_comprometimento, calcular_parcela, decidir

BOM_PAGADOR = Historico(score=780, dividas_em_atraso=0)


@pytest.mark.parametrize(
    "valor, parcelas, esperado",
    [
        ("1000", 1, "1025.00"),     # 1 parcela: valor + 2,5% de juros
        ("10000", 12, "974.87"),
        ("100000", 48, "3600.60"),
    ],
)
def test_calcular_parcela(valor, parcelas, esperado):
    assert calcular_parcela(Decimal(valor), parcelas) == Decimal(esperado)


def test_parcelas_somam_mais_que_o_valor_pedido():
    parcela = calcular_parcela(Decimal("10000"), 12)
    assert parcela * 12 > Decimal("10000")


def test_calcular_comprometimento():
    assert calcular_comprometimento(Decimal("900"), Decimal("3000")) == Decimal("0.3000")


def test_aprovado():
    resultado = decidir(Decimal("5000"), Decimal("1000"), BOM_PAGADOR)

    assert resultado.decisao == Decisao.APROVADO
    assert resultado.motivos == []


@pytest.mark.parametrize(
    "parcela, decisao",
    [
        ("899.99", Decisao.APROVADO),
        ("900.00", Decisao.APROVADO),     # exatamente 30%: ainda pode
        ("900.01", Decisao.REPROVADO),    # 1 centavo acima: não pode
    ],
)
def test_fronteira_do_comprometimento(parcela, decisao):
    resultado = decidir(Decimal("3000"), Decimal(parcela), BOM_PAGADOR)
    assert resultado.decisao == decisao


@pytest.mark.parametrize(
    "renda, decisao",
    [
        ("1499.99", Decisao.REPROVADO),
        ("1500.00", Decisao.APROVADO),
    ],
)
def test_fronteira_da_renda_minima(renda, decisao):
    resultado = decidir(Decimal(renda), Decimal("100"), BOM_PAGADOR)
    assert resultado.decisao == decisao


@pytest.mark.parametrize(
    "score, decisao",
    [
        (499, Decisao.REPROVADO),
        (500, Decisao.EM_ANALISE),
        (699, Decisao.EM_ANALISE),
        (700, Decisao.APROVADO),
    ],
)
def test_fronteiras_do_score(score, decisao):
    historico = Historico(score=score, dividas_em_atraso=0)
    resultado = decidir(Decimal("5000"), Decimal("1000"), historico)
    assert resultado.decisao == decisao


def test_dividas_em_atraso_reprovam_mesmo_com_score_bom():
    historico = Historico(score=900, dividas_em_atraso=1)

    resultado = decidir(Decimal("5000"), Decimal("1000"), historico)

    assert resultado.decisao == Decisao.REPROVADO
    assert resultado.motivos == ["Possui dívidas em atraso"]


def test_sem_historico_vai_para_analise():
    resultado = decidir(Decimal("5000"), Decimal("1000"), None)

    assert resultado.decisao == Decisao.EM_ANALISE
    assert resultado.motivos == ["CPF sem histórico de crédito"]


def test_reprovacao_mostra_todos_os_motivos():
    historico = Historico(score=400, dividas_em_atraso=3)

    resultado = decidir(Decimal("1000"), Decimal("900"), historico)

    assert resultado.decisao == Decisao.REPROVADO
    assert resultado.motivos == [
        "Renda abaixo do mínimo de R$ 1.500,00",
        "Parcela compromete mais de 30% da renda",
        "Possui dívidas em atraso",
        "Score abaixo do mínimo",
    ]


def test_reprovacao_vence_analise():
    historico = Historico(score=600, dividas_em_atraso=0)

    resultado = decidir(Decimal("1000"), Decimal("100"), historico)

    assert resultado.decisao == Decisao.REPROVADO
    assert resultado.motivos == ["Renda abaixo do mínimo de R$ 1.500,00"]