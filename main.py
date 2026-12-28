from fastapi import FastAPI

import regras
from bureau import consultar_historico
from cpf import mascarar_cpf
from modelos import PedidoCredito, ResultadoAnalise

app = FastAPI(
    title="Análise de Crédito",
    description="API que simula uma análise de crédito. Projeto de estudo: dados fictícios.",
    version="0.1.0",
)


@app.get("/saude", tags=["Sistema"])
def saude():
    return {"status": "ok"}


@app.get("/sobre", tags=["Sistema"])
def sobre():
    return {"app": "analise-credito", "versao": app.version}


@app.get("/regras", tags=["Sistema"])
def ver_regras():
    return{
        "taxa_juros_mensal": regras.TAXA_JUROS_MENSAL,
        "renda_minima": regras.RENDA_MINIMA,
        "score_minimo": regras.SCORE_MINIMO,
        "score_bom": regras.SCORE_BOM,
        "comprometimento_maximo": regras.COMPROMETIMENTO_MAXIMO,
    }


@app.post("/analises", status_code = 201, response_model=ResultadoAnalise, tags = ["Análises"])
def criar_analise(pedido: PedidoCredito):
    valor_parcela = regras.calcular_parcela(pedido.valor_solicitado, pedido.parcelas)
    historico = consultar_historico(pedido.cpf)
    resultado = regras.decidir(pedido.renda_mensal, valor_parcela, historico)

    return ResultadoAnalise(
        decisao=resultado.decisao,
        cpf=mascarar_cpf(pedido.cpf),
        valor_solicitado=pedido.valor_solicitado,
        parcelas=pedido.parcelas,
        valor_parcela=valor_parcela,
        comprometimento=resultado.comprometimento,
        motivos=resultado.motivos,
    )