from fastapi import FastAPI

from cpf import mascarar_cpf
from modelos import PedidoCredito, PedidoRecebido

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


@app.post("/analises", status_code = 201, response_model=PedidoRecebido, tags = ["Análises"])
def criar_analise(pedido: PedidoCredito):
    return PedidoRecebido(
        status = "recebido",
        cpf = mascarar_cpf(pedido.cpf),
        renda_mensal = pedido.renda_mensal,
        valor_solicitado = pedido.valor_solicitado,
        parcelas = pedido.parcelas,
    )