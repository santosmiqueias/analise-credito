import json 
import os
from functools import cache

from kafka import KafkaProducer

SERVIDOR_KAFKA = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPICOS_ANALISES = "analises-concluidas"


class PublicadorKafka:
    def __init__(self, servidor):
        self.produtor = KafkaProducer(bootstrap_servers=servidor, max_block_ms=5000)

    def publicar(self, topico, chave, evento):
        dados = json.dumps(evento).encode("utf-8")
        envio = self.produtor.send(topico, key=chave.encode("utf-8"), value=dados)
        envio.get(timeout=5)


@cache
def obter_publicador():
    return PublicadorKafka(SERVIDOR_KAFKA)