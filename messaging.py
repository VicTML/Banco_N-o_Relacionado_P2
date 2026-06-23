import os
import json
import aio_pika
from aiokafka import AIOKafkaProducer

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_SERVERS", "localhost:9092")

async def publish_to_rabbitmq(order_data: dict):
    conexao = await aio_pika.connect_robust(RABBITMQ_URL)
    async with conexao:
        canal = await conexao.channel()
        fila = await canal.declare_queue("order_created_queue", durable=True)
        
        message_body = json.dumps(order_data).encode()
        await canal.default_exchange.publish(
            aio_pika.Message(body=message_body),
            routing_key=fila.name,
        )

async def publish_to_kafka(order_data: dict):
    produtor = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
    await produtor.start()
    try:
        message_body = json.dumps(order_data).encode()
        await produtor.send_and_wait("order_events", message_body)
    finally:
        await produtor.stop()