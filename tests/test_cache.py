from tabelas import HistoricoCredito

PEDIDO = {
    "cpf": "123.456.789-09",
    "renda_mensal": 4500,
    "valor_solicitado": 10000,
    "parcelas": 12,
}


def test_historico_vai_para_o_cache(client, redis):
    client.post("/analises", json=PEDIDO)

    assert redis.get("historico:12345678909") == '{"score": 780, "dividas_em_atraso": 0}'
    assert 0 < redis.ttl("historico:12345678909") <= 300


def test_segunda_consulta_usa_o_cache(client, redis, sessao):
    client.post("/analises", json=PEDIDO)

    historico = sessao.get(HistoricoCredito, "12345678909")
    historico.score = 450
    sessao.commit()

    resposta = client.post("/analises", json=PEDIDO)
    assert resposta.json()["decisao"] == "APROVADO"

    redis.delete("historico:12345678909")

    resposta = client.post("/analises", json=PEDIDO)
    assert resposta.json()["decisao"] == "REPROVADO"


def test_cpf_sem_historico_nao_vai_para_o_cache(client, redis):
    pedido = dict(PEDIDO, cpf="222.333.444-05")

    client.post("/analises", json=pedido)

    assert redis.exists("historico:222333444-05") == 0