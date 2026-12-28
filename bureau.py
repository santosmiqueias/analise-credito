from regras import Historico


HISTORICOS = {
    "12345678909": Historico(score=780, dividas_em_atraso=0), 
    "11144477735": Historico(score=620, dividas_em_atraso=0),
    "98765432100": Historico(score=450, dividas_em_atraso=0),
    "11122233396": Historico(score=720, dividas_em_atraso=2),
}


def consultar_historico(cpf):
    return HISTORICOS.get(cpf)