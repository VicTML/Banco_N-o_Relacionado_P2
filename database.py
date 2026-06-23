import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
cliente = AsyncIOMotorClient(MONGO_URL)
db = cliente.ecommerce_db
ordem_pedidos = db.orders