from fastapi import FastAPI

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