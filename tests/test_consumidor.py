import json
from types import SimpleNamespace

import pytest

from notificador.consumidor import ErroTemporario, com_retry, montar_registro_dlq, processar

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


class FuncaoQueFalha:
    def __init__(self, falhas, erro=ErroTemporario("serviço fora do ar")):
        self.falhas = falhas
        self.erro = erro
        self.chamadas = 0

    def __call__(self):
        self.chamadas += 1
        if self.chamadas <= self.falhas:
            raise self.erro
        return "ok"


def test_retry_tenta_de_novo_e_dobra_a_espera():
    funcao = FuncaoQueFalha(falhas=2)
    esperas = []

    assert com_retry(funcao, dormir=esperas.append) == "ok"
    assert funcao.chamadas == 3
    assert esperas == [1, 2]


def test_retry_desiste_depois_da_ultima_tentativa():
    funcao = FuncaoQueFalha(falhas=10)
    esperas = []

    with pytest.raises(ErroTemporario):
        com_retry(funcao, dormir=esperas.append)
    assert funcao.chamadas == 3
    assert esperas == [1, 2]


def test_retry_nao_repete_erro_que_nao_e_temporario():
    funcao = FuncaoQueFalha(falhas=10, erro=KeyError("cpf"))

    with pytest.raises(KeyError):
        com_retry(funcao, dormir=lambda segundos: None)
    assert funcao.chamadas == 1


def test_processar_envia_a_mensagem_montada(redis):
    enviados = []

    processar(json.dumps(EVENTO).encode(), redis, enviar=lambda evento, texto: enviados.append(texto))

    assert enviados == ["Boa notícia! Seu crédito de R$ 10000.00 foi aprovado em 12x de R$ 974.87."]


@pytest.mark.parametrize("valor", [b"isso nao e json", json.dumps({"id": 1}).encode()])
def test_processar_falha_com_mensagem_malformada(valor, redis):
    with pytest.raises(Exception):
        processar(valor, redis, enviar=lambda evento, texto: None)


def test_registro_da_dlq_guarda_o_erro_e_a_mensagem_original():
    mensagem = SimpleNamespace(partition=2, offset=7, value=b"isso nao e json")

    registro = montar_registro_dlq(mensagem, KeyError("cpf"))

    assert registro == {
        "erro": "KeyError: 'cpf'",
        "particao": 2,
        "offset": 7,
        "valor": "isso nao e json",
    }

def test_processar_marca_a_analise_como_notificada(redis):
    processar(json.dumps(EVENTO).encode(), redis, enviar=lambda evento, texto: None)

    assert redis.exists("notificado:1") == 1
    assert 0 < redis.ttl("notificado:1") <= 7 * 24 * 60 * 60


def test_processar_ignora_evento_repetido(redis):
    enviados = []
    valor = json.dumps(EVENTO).encode()

    processar(valor, redis, enviar=lambda evento, texto: enviados.append(texto))
    processar(valor, redis, enviar=lambda evento, texto: enviados.append(texto))

    assert len(enviados) == 1


def test_falha_no_envio_nao_marca_como_notificada(redis):
    def enviar_que_falha(evento, texto):
        raise ErroTemporario("serviço fora do ar")

    with pytest.raises(ErroTemporario):
        processar(json.dumps(EVENTO).encode(), redis, enviar=enviar_que_falha, dormir=lambda segundos: None)

    assert redis.exists("notificado:1") == 0