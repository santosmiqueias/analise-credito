from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from redis import Redis
from sqlalchemy.orm import Session

import regras
from banco import obter_sessao
from bureau import consultar_historico
from cache import obter_redis
from cpf import mascarar_cpf
from eventos import TOPICOS_ANALISES, PublicadorKafka, obter_publicador
from limite import verificar_limite
from modelos import PedidoCredito, ResultadoAnalise
from tabelas import Analise

app = FastAPI(
    title="Análise de Crédito",
    description="API que simula uma análise de crédito. Projeto de estudo: dados fictícios.",
    version="0.1.0",
)

SessaoDep = Annotated[Session, Depends(obter_sessao)]
RedisDep = Annotated[Redis, Depends(obter_redis)]
PublicadorDep = Annotated[PublicadorKafka, Depends(obter_publicador)]


def limitar_pedidos(request: Request, redis: RedisDep):
    verificar_limite(redis, request.client.host)


def para_resposta(analise):
    return ResultadoAnalise(
        id=analise.id,
        decisao=analise.decisao,
        cpf=mascarar_cpf(analise.cpf),
        valor_solicitado=analise.valor_solicitado,
        parcelas=analise.parcelas,
        valor_parcela=analise.valor_parcela,
        comprometimento=analise.comprometimento,
        motivos=analise.motivos,
    )


@app.get("/saude", tags=["Sistema"])
def saude():
    return {"status": "OK"}


@app.get("/sobre", tags=["Sistema"])
def sobre():
    return {"app": "analise-credito", "versao": app.version}


@app.get("/regras", tags=["Sistema"])
def ver_regras():
    return {
        "taxa_juros_mensal": regras.TAXA_JUROS_MENSAL,
        "renda_minima": regras.RENDA_MINIMA,
        "score_minimo": regras.SCORE_MINIMO,
        "score_bom": regras.SCORE_BOM,
        "comprometimento_maximo": regras.COMPROMETIMENTO_MAXIMO,
    }


@app.post(
        "/analises", 
        status_code=201, 
        response_model=ResultadoAnalise, 
        tags=["Análises"],
        dependencies=[Depends(limitar_pedidos)],
)

def criar_analise(
    pedido: PedidoCredito, 
    sessao: SessaoDep, 
    redis: RedisDep,
    publicador: PublicadorDep,
    ):
    valor_parcela = regras.calcular_parcela(pedido.valor_solicitado, pedido.parcelas)
    historico = consultar_historico(sessao, redis, pedido.cpf)
    resultado = regras.decidir(pedido.renda_mensal, valor_parcela, historico)

    analise = Analise(
        cpf=pedido.cpf,
        renda_mensal=pedido.renda_mensal,
        valor_solicitado=pedido.valor_solicitado,
        parcelas=pedido.parcelas,
        valor_parcela=valor_parcela,
        comprometimento=resultado.comprometimento,
        decisao=resultado.decisao,
        motivos=resultado.motivos,
    )
    sessao.add(analise)
    sessao.commit()
    sessao.refresh(analise)

    resposta = para_resposta(analise)
    publicador.publicar(TOPICOS_ANALISES, str(analise.id), resposta.model_dump(mode="json"))
    return resposta


@app.get("/analises/{analise_id}", response_model=ResultadoAnalise, tags=["Análises"])
def buscar_analise(analise_id: int, sessao: SessaoDep):
    analise = sessao.get(Analise, analise_id)
    if analise is None:
        raise HTTPException(status_code=404, detail="Análise não encontrada")
    return para_resposta(analise)