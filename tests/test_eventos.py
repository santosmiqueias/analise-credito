PEDIDO = {
    "cpf": "123.456.789-09",
    "renda_mensal": 4500,
    "valor_solicitado": 10000,
    "parcelas": 12,
}


def test_analise_publica_um_evento(client, publicador):
    resposta = client.post("/analises", json=PEDIDO)

    assert publicador.eventos == [("analises-concluidas", "1", resposta.json())]


def test_evento_nao_tem_o_cpf_completo(client, publicador):
    client.post("/analises", json=PEDIDO)

    _, _, evento = publicador.eventos[0]
    assert evento["cpf"] == "***.456.789-**"


def test_pedido_invalido_nao_publica_evento(client, publicador):
    client.post("/analises", json=dict(PEDIDO, parcelas=0))

    assert publicador.eventos == []