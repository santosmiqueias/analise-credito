import json 
import os

from kafka import KafkaConsumer

from notificador.mensagens import montar_mensagem

SERVIDOR_KAFKA = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPICOS_ANALISES = "analises-concluidas"


def main():
    consumidor = KafkaConsumer(
        TOPICOS_ANALISES,
        bootstrap_servers=SERVIDOR_KAFKA,
        group_id="notificador",
        auto_offset_reset="earliest",
    )
    print("Notificador esperando eventos... (Ctrl+C para sair)")

    try:
        for mensagem in consumidor:
            evento = json.loads(mensagem.value)
            print(f"[análise {evento['id']}] para {evento['cpf']}: {montar_mensagem(evento)}")
    except KeyboardInterrupt:
        print("\nNotificador desligado.")
    finally:
        consumidor.close()


if __name__ == "__main__":
    main()