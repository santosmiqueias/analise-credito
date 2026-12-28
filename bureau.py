from regras import Historico
from tabelas import HistoricoCredito


def consultar_historico(sessao, cpf):
    registro = sessao.get(HistoricoCredito, cpf)
    if registro is None:
        return None
    return Historico(score=registro.score, dividas_em_atraso=registro.dividas_em_atraso)