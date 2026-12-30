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

## Limitações conhecidas

Nenhum sistema cobre todos os cenários de falha. Estes são os pontos que identifiquei testando o projeto, com o impacto de cada um e como eu resolveria.

### 1. Redis fora do ar faz o notificador mandar mensagens válidas para a DLQ

**O que acontece:** antes de enviar uma notificação, o notificador consulta o Redis para saber se aquela análise já foi notificada (idempotência). Se o Redis estiver indisponível, essa consulta levanta um `ConnectionError`. Como o `main()` trata qualquer exceção do mesmo jeito, a mensagem vai para a DLQ.

**Impacto:** a mensagem não tinha defeito nenhum. Mesmo que o Redis volte segundos depois, ela continua na DLQ e o cliente não é notificado. A DLQ deveria guardar só mensagens com defeito (JSON inválido, campos faltando), e não vítimas de uma falha de infraestrutura.

**Como resolver:** separar os dois tipos de erro. Quando o erro for de conexão, o notificador deve cair de propósito, **sem** fazer o commit do offset. O `restart: on-failure` do Docker Compose sobe o contêiner de novo e, como a mensagem não foi confirmada, o Kafka entrega ela outra vez. Quando o Redis voltar, ela é processada normalmente. Só mensagens com defeito continuariam indo para a DLQ.

### 2. O Redis é um ponto único de falha da API

**O que acontece:** a API usa o Redis em duas partes: no limite de pedidos por IP e no cache do histórico do birô. Se o Redis cair, qualquer `POST /analises` responde `500 Internal Server Error`, antes mesmo de salvar a análise ou publicar o evento no Kafka.

**Impacto:** um componente que existe para **acelerar** o sistema (o cache) acaba **derrubando** o sistema. Nenhuma análise pode ser feita enquanto o Redis estiver fora.

**Como resolver:** tratar o Redis como opcional na API (degradação graciosa). Se o cache falhar, a API consulta o histórico direto no banco, só que mais devagar. Para o limite de pedidos, é preciso escolher entre liberar os pedidos sem limite (*fail open*, prioriza a disponibilidade) ou bloquear tudo (*fail closed*, prioriza a proteção). Em ambos os casos, a falha deve ser registrada em log para alguém investigar.

### 3. As mensagens da DLQ não são reprocessadas

**O que acontece:** as mensagens que vão para o tópico `analises-concluidas-dlq` ficam guardadas lá, com o erro, a partição, o offset e o conteúdo original. Mas nada lê esse tópico.

**Impacto:** depois de corrigir a causa do problema, não há um jeito automático de reenviar essas mensagens. Além disso, num replay do tópico principal, as mensagens com defeito vão para a DLQ de novo, criando registros repetidos.

**Como resolver:** criar um script ou endpoint administrativo que lê a DLQ, permite revisar as mensagens e republica as que foram corrigidas no tópico principal. A idempotência do notificador já garante que uma mensagem republicada por engano não gera notificação duplicada. Também valeria um alerta quando a DLQ receber mensagens, para que elas não passem despercebidas.

### 4. Ainda existe uma janela mínima para duplicatas

**O que acontece:** o notificador envia a notificação e só depois grava a marca no Redis. Se ele cair exatamente entre esses dois passos, a mensagem volta sem marca e a notificação é enviada de novo.

**Impacto:** muito raro, e o efeito é uma notificação repetida, não uma perda. A ordem foi escolhida de propósito: marcar **antes** de enviar trocaria o risco de duplicar pelo risco de o cliente **nunca** receber a notificação, que é pior.

**Por que não dá para eliminar:** "exatamente uma vez" não é possível quando o efeito sai do sistema, como um SMS ou e-mail. O que dá para fazer é diminuir a janela. Se o serviço de envio aceitasse uma chave de idempotência (por exemplo, o `id` da análise), ele mesmo poderia descartar o envio repetido.

### 5. A marca de idempotência expira em 7 dias

**O que acontece:** a marca `notificado:{id}` é gravada no Redis com validade de 7 dias, para a memória não crescer para sempre.

**Impacto:** se um tópico for relido (replay) com mensagens de mais de 7 dias, essas análises serão notificadas de novo. A marca também se perde se o Redis for reiniciado sem persistência, que é o caso do Docker Compose atual.

**Como resolver:** guardar a data de envio da notificação na própria tabela de análises, no PostgreSQL. Assim, o registro fica permanente e sobrevive a reinícios. O Redis poderia continuar como uma camada rápida na frente do banco.

### Fora do escopo deste projeto

Por ser um projeto de estudo, alguns itens que um sistema em produção teria ficaram de fora:

- **Autenticação e autorização** na API
- **Migrações de banco** (as tabelas são criadas pelo `criar_banco.py`)
- **Logs estruturados, métricas e rastreamento** (hoje os logs são `print`)
- **Persistência de dados do Kafka e do Redis** no Docker Compose (os dados somem com `docker compose down`)
- **Envio real** de SMS ou e-mail (o notificador apenas imprime a mensagem)