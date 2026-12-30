# Análise de Crédito

[![Testes](https://github.com/santosmiqueias/analise-credito/actions/workflows/testes.yml/badge.svg)](https://github.com/santosmiqueias/analise-credito/actions/workflows/testes.yml)

API que simula a análise de um pedido de crédito: recebe CPF, renda, valor e número de parcelas, consulta o histórico do cliente e decide se o crédito é **aprovado**, **reprovado** ou fica **em análise**.

> Projeto de estudo. Todos os dados são fictícios.

## Tecnologias

- **Python 3.15** e **FastAPI** (API e documentação automática)
- **Pydantic** (validação do pedido e do CPF)
- **PostgreSQL** + **SQLAlchemy** (análises salvas e birô de crédito)
- **Redis** (cache do birô e limite de pedidos por IP)
- **Kafka** (evento a cada análise, lido por um serviço notificador)
- **Resiliência:** validação das variáveis na subida, commit manual, retry com backoff, DLQ e idempotência no notificador
- **Docker** e **Docker Compose** (sistema completo com um comando)
- **pytest** + **GitHub Actions** (75 testes rodando a cada push)

## Arquitetura

```mermaid
flowchart LR
    Cliente -->|POST /analises| API[API FastAPI]
    API -->|salva a análise| PG[(PostgreSQL)]
    API -->|cache e limite| RD[(Redis)]
    API -->|publica o evento| KF[[Kafka]]
    KF -->|analises-concluidas| NT[Notificador]
```

## Regras da análise

| Regra | Resultado |
|---|---|
| Renda abaixo de R$ 1.500 | Reprovado |
| Parcela acima de 30% da renda | Reprovado |
| Dívidas em atraso | Reprovado |
| Score abaixo de 500 | Reprovado |
| Score entre 500 e 699 | Em análise |
| CPF sem histórico | Em análise |
| Nenhuma das anteriores | Aprovado |

A parcela é calculada pela **Tabela Price**, com juros de 2,5% ao mês.

## Como rodar

Precisa apenas do **Docker**:

```bash
git clone https://github.com/santosmiqueias/analise-credito.git
cd analise-credito
docker compose up -d --build
```

Depois, abra a documentação interativa em **http://localhost:8000/docs**.

Para ver as mensagens do notificador:

```bash
docker compose logs -f notificador
```

## Exemplo

```bash
curl -X POST http://localhost:8000/analises \
  -H "Content-Type: application/json" \
  -d '{"cpf": "123.456.789-09", "renda_mensal": 4500, "valor_solicitado": 10000, "parcelas": 12}'
```

Resposta (o CPF volta mascarado):

```json
{
  "id": 1,
  "decisao": "APROVADO",
  "cpf": "***.456.789-**",
  "valor_solicitado": "10000.00",
  "parcelas": 12,
  "valor_parcela": "974.87",
  "comprometimento": "0.2166",
  "motivos": []
}
```

## Testes

Os testes não precisam de Docker: usam SQLite em memória, fakeredis e um publicador de teste no lugar do Kafka.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```