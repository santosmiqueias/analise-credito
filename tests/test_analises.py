import pytest

PEDIDO = {
    "cpf": "123.456.789-09",
    "renda_mensal": 4500,
    "valor_solicitado": 10000,
    "parcelas": 12,
}


def campos_com_erro(resposta):
    return [erro["loc"][-1] for erro in resposta.json()["detail"]]


def test_pedido_valido(client):
    resposta = client.post("/analises", json=PEDIDO)

    assert resposta.status_code == 201
    assert resposta.json() == {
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
    "cpf, decisao, motivos",
    [
        ("111.444.777-35", "EM_ANALISE", ["Score intermediário: precisa de análise manual"]),
        ("987.654.321-00", "REPROVADO", ["Score abaixo do mínimo"]),
        ("111.222.333-96", "REPROVADO", ["Possui dívidas em atraso"]),
        ("222.333.444-05", "EM_ANALISE", ["CPF sem histórico de crédito"]),
    ],
)
def test_decisao_depende_do_historico(client, cpf, decisao, motivos):
    pedido = dict(PEDIDO, cpf=cpf)

    resposta = client.post("/analises", json=pedido)

    assert resposta.status_code == 201
    assert resposta.json()["decisao"] == decisao
    assert resposta.json()["motivos"] == motivos


def test_valor_alto_para_a_renda_e_reprovado(client):
    pedido = dict(PEDIDO, renda_mensal=1500, valor_solicitado=100000)

    resposta = client.post("/analises", json=pedido)

    assert resposta.json()["decisao"] == "REPROVADO"
    assert resposta.json()["motivos"] == ["Parcela compromete mais de 30% da renda"]


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("cpf", "123.456.789-00"),
        ("renda_mensal", 0),
        ("renda_mensal", -100),
        ("renda_mensal", 10.555),
        ("valor_solicitado", 50),
        ("parcelas", 0),
        ("parcelas", 49),
    ],
)
def test_pedido_com_valor_invalido(client, campo, valor):
    pedido = dict(PEDIDO, **{campo: valor})

    resposta = client.post("/analises", json=pedido)

    assert resposta.status_code == 422
    assert campos_com_erro(resposta) == [campo]


def test_pedido_sem_campos(client):
    resposta = client.post("/analises", json={"cpf": "123.456.789-09"})

    assert resposta.status_code == 422
    assert campos_com_erro(resposta) == ["renda_mensal", "valor_solicitado", "parcelas"]


def test_campo_extra_e_recusado(client):
    pedido = dict(PEDIDO, aprovado=True)

    resposta = client.post("/analises", json=pedido)

    assert resposta.status_code == 422
    assert campos_com_erro(resposta) == ["aprovado"]


def test_buscar_analise_salva(client):
    criada = client.post("/analises", json=PEDIDO).json()

    resposta = client.get(f"/analises/{criada['id']}")

    assert resposta.status_code == 200
    assert resposta.json() == criada


def test_cada_analise_recebe_um_id_novo(client):
    primeira = client.post("/analises", json=PEDIDO).json()
    segunda = client.post("/analises", json=PEDIDO).json()

    assert segunda["id"] == primeira["id"] + 1


def test_buscar_analise_que_nao_existe(client):
    resposta = client.get("/analises/999")

    assert resposta.status_code == 404
    assert resposta.json() == {"detail": "Análise não encontrada"}


def test_id_que_nao_e_numero(client):
    resposta = client.get("/analises/abc")

    assert resposta.status_code == 422