import json
from dataclasses import asdict

from regras import Historico
from tabelas import HistoricoCredito

TEMPO_NO_CACHE = 300 # segundos (5 minutos)


def consultar_historico(sessao, redis,cpf):
    chave = f"historico:{cpf}"

    guardado = redis.get(chave)
    if guardado is not None:
        return Historico(**json.loads(guardado))

    registro = sessao.get(HistoricoCredito, cpf)
    if registro is None:
        return None

    historico = Historico(score=registro.score, dividas_em_atraso=registro.dividas_em_atraso)
    redis.set(chave, json.dumps(asdict(historico)), ex=TEMPO_NO_CACHE)
    return historico