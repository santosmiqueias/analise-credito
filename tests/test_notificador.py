import pytest

from notificador.mensagens import montar_mensagem

EVENTO = {
    "id": 1,
    "decisao": "APROVADO",
    "cpf": "***.456.789-**",
    "valor_solicitado": "10000.00",
    "parcelas": 12,
    "valor_parcela": "974.87",
    "comprometimento": "0.2166",
    "motivos": [],
}


@pytest.mark.parametrize(
    "decisao, motivos, mensagem",
    [
        ("APROVADO", [], "Boa notícia! Seu crédito de R$ 10000.00 foi aprovado em 12x de R$ 974.87."),
        (
            "EM_ANALISE",
            ["Score intermediário: precisa de análise manual"],
            "Recebemos seu pedido de R$ 10000.00. Ele está em análise e logo daremos uma resposta.",
        ),
        (
            "REPROVADO",
            ["Score abaixo do mínimo", "Possui dívidas em atraso"],
            "Seu pedido de R$ 10000.00 não foi aprovado desta vez. "
            "Motivo: Score abaixo do mínimo; Possui dívidas em atraso.",
        ),
    ],
)
def test_montar_mensagem(decisao, motivos, mensagem):
    evento = dict(EVENTO, decisao=decisao, motivos=motivos)

    assert montar_mensagem(evento) == mensagem