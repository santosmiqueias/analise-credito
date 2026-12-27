from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

def test_saude():
    resposta = client.get("/saude")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}



def test_sobre():
    resposta = client.get("/sobre")

    assert resposta.json() == {"app": "analise-credito", "versao": "0.1.0"}


def test_rota_que_nao_existe():
    resposta = client.get("/nao-existe")

    assert resposta.status_code == 404
    assert resposta.json() == {"detail": "Not Found"}