PEDIDO = {
    "cpf": "123.456.789-09",
    "renda_mensal": 4500,
    "valor_solicitado": 10000,
    "parcelas": 12,
}


def test_sexto_pedido_no_minuto_e_bloqueado(client):
    for _ in range(5):
        resposta = client.post("/analises", json=PEDIDO)
        assert resposta.status_code == 201

    resposta = client.post("/analises", json=PEDIDO)

    assert resposta.status_code == 429
    assert resposta.json() == {"detail": "Muitos pedidos. Tente de novo daqui a pouco."}
    assert 0 < int(resposta.headers["Retry-After"]) <= 60


def test_limite_volta_quando_a_janela_acaba(client, redis):
    for _ in range(6):
        client.post("/analises", json=PEDIDO)

    redis.delete("limite:testclient")

    resposta = client.post("/analises", json=PEDIDO)
    assert resposta.status_code == 201


def test_outras_rotas_nao_tem_limite(client):
    for _ in range(10):
        resposta = client.get("/saude")
        assert resposta.status_code == 200