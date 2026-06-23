from fastapi import FastAPI, HTTPException
from models import OrderCreate, OrderResponse
from database import ordem_pedidos
from messaging import publish_to_rabbitmq, publish_to_kafka
import uuid
import asyncio

app = FastAPI(title="Order Management API")

@app.post("/orders", response_model=OrderResponse, status_code=201)
async def create_order(order: OrderCreate):
    order_id = str(uuid.uuid4())
    order_dict = {
        "id": order_id,
        "nome_cliente": order.nome_cliente,
        "produto_cliente": order.produto_cliente,
        "quantidade": order.quantidade,
        "status": "PENDENTE"
    }
    
    # 1) Salvado no Mongo
    await ordem_pedidos.insert_one(order_dict.copy())
    
    # Remover o id do Mongo pra serialização não Quebrar
    if "_id" in order_dict:
        del order_dict["_id"]

    # 2) Filas Publicadas de Forma Assíncrona (em background para não travar o retorno)
    # Em um ambiente rigoroso, as falahs serão tratadas aqui.
    asyncio.create_task(publish_to_rabbitmq({"id": order_id, "status": "PENDENTE"}))
    asyncio.create_task(publish_to_kafka(order_dict))
    
    return order_dict

@app.get("/orders", response_model=list[OrderResponse])
async def list_orders():
    orders = []
    cursor = ordem_pedidos.find({})
    async for documentos in cursor:
        documentos["id"] = documentos["id"]
        orders.append(documentos)
    return orders