import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

PEDIDO = {
    "cpf": "123.456.789-09",
    "renda_mensal": 4500,
    "valor_solicitado": 10000,
    "parcelas": 12,
}


def campos_com_erro(resposta):
    return [erro["loc"][-1] for erro in resposta.json()["detail"]]


def test_pedido_valido():
    resposta = client.post("/analises", json=PEDIDO)

    assert resposta.status_code == 201
    assert resposta.json() == {
        "status": "recebido",
        "cpf": "***.456.789-**",
        "renda_mensal": "4500",
        "valor_solicitado": "10000",
        "parcelas": 12,
    }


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
def test_pedido_com_valor_invalido(campo, valor):
    pedido = dict(PEDIDO, **{campo: valor})

    resposta = client.post("/analises", json=pedido)

    assert resposta.status_code == 422
    assert campos_com_erro(resposta) == [campo]


def test_pedido_sem_campos():
    resposta = client.post("/analises", json={"cpf": "123.456.789-09"})

    assert resposta.status_code == 422
    assert campos_com_erro(resposta) == ["renda_mensal", "valor_solicitado", "parcelas"]


def test_campo_extra_e_recusado():
    pedido = dict(PEDIDO, aprovado=True)

    resposta = client.post("/analises", json=pedido)

    assert resposta.status_code == 422
    assert campos_com_erro(resposta) == ["aprovado"]