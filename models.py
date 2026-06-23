from pydantic import BaseModel, Field
from typing import Optional
from uuid import uuid4

class OrderCreate(BaseModel):
    nome_cliente: str
    produto_cliente: str
    quantidade: int

class OrderResponse(BaseModel):
    id: str
    nome_cliente: str
    produto_cliente: str
    quantidade: int
    status: str

    class Config:
        preencher_por_nome = True