import json
import time

from kafka import KafkaConsumer, KafkaProducer
from redis import Redis

from config import ler_obrigatoria
from notificador.mensagens import montar_mensagem

TOPICOS_ANALISES = "analises-concluidas"
TOPICO_DLQ = "analises-concluidas-dlq"
TENTATIVAS = 3
ESPERA_INICIAL = 1
VALIDADE_DA_MARCA = 7 * 24 * 60 * 60 # 7 dias, em segundos

class ErroTemporario(Exception):
    """Falha que pode dar certo numa nova tentativa (rede, serviço fora do ar)."""


def enviar(evento, texto):
    # No mundo real, aqui entraria a chamada a um serviço de SMS ou e-mail.
    print(f"[análise {evento['id']}] para {evento['cpf']}: {texto}")


def com_retry(funcao, tentativas=TENTATIVAS, espera=ESPERA_INICIAL, dormir=time.sleep):
    for tentativa in range(1, tentativas + 1):
        try:
            return funcao()
        except ErroTemporario as erro:
            if tentativa == tentativas:
                raise
            print(f"Tentativa {tentativa} falhou ({erro}). Nova tentativa em {espera}s.")
            dormir(espera)
            espera *= 2


def processar(valor, redis, enviar=enviar, dormir=time.sleep):
    evento = json.loads(valor)
    chave = f"notificado:{evento['id']}"

    if redis.exists(chave):
        print(f"[análise {evento['id']}] já notificada. Duplicada ignorada.")
        return

    texto = montar_mensagem(evento)
    com_retry(lambda: enviar(evento, texto), dormir=dormir)
    redis.set(chave, 1, ex=VALIDADE_DA_MARCA)


def montar_registro_dlq(mensagem, erro):
    return {
        "erro": f"{type(erro).__name__}: {erro}",
        "particao": mensagem.partition,
        "offset": mensagem.offset,
        "valor": mensagem.value.decode("utf-8", errors="replace"),
    }


def main():
    servidor = ler_obrigatoria("KAFKA_BOOTSTRAP_SERVERS")
    consumidor = KafkaConsumer(
        TOPICOS_ANALISES,
        bootstrap_servers=servidor,
        group_id="notificador",
        auto_offset_reset="earliest",
        enable_auto_commit=False,
    )
    produtor = KafkaProducer(bootstrap_servers=servidor)
    redis = Redis.from_url(ler_obrigatoria("REDIS_URL"))
    print("Notificador esperando eventos... (Ctrl+C para sair)")

    try:
        for mensagem in consumidor:
            try:
                processar(mensagem.value, redis)
            except Exception as erro:
                registro = montar_registro_dlq(mensagem, erro)
                produtor.send(TOPICO_DLQ, json.dumps(registro).encode("utf-8")).get(timeout=5)
                print(f"Mensagem do offset {mensagem.offset} enviada para a DLQ: {registro['erro']}")
            consumidor.commit()
    except KeyboardInterrupt:
        print("\nNotificador desligado.")
    finally:
        consumidor.close()
        produtor.close()


if __name__ == "__main__":
    main()