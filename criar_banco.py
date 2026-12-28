from banco import Base, SessaoLocal, engine
from tabelas import HistoricoCredito

# Dados FICTÍCIOS: simulam um birô de crédito (como Serasa ou SPC).
HISTORICOS = [
    HistoricoCredito(cpf="12345678909", score=780, dividas_em_atraso=0),  # bom pagador
    HistoricoCredito(cpf="11144477735", score=620, dividas_em_atraso=0),  # score intermediário
    HistoricoCredito(cpf="98765432100", score=450, dividas_em_atraso=0),  # score baixo
    HistoricoCredito(cpf="11122233396", score=720, dividas_em_atraso=2),  # dívidas em atraso
]


def criar_tabelas():
    Base.metadata.create_all(engine)


def popular_historicos(sessao):
    for historico in HISTORICOS:
        sessao.merge(historico)
    sessao.commit()


if __name__ == "__main__":
    criar_tabelas()
    with SessaoLocal() as sessao:
        popular_historicos(sessao)
    print("Tabelas criadas e históricos fictícios inseridos.")