import pytest
from httpx import AsyncClient
from main import app
from unittest.mock import patch
from database import ordem_pedidos

@pytest.fixture(autouse=True)
async def clean_db():
    # Limpa a coleção antes de cada teste para não poluir
    await ordem_pedidos.delete_many({})

@pytest.mark.asyncio
@patch("main.publish_to_rabbitmq")
@patch("main.publish_to_kafka")
async def test_create_order(mock_kafka, mock_rabbitmq):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/orders", json={
            "nome_cliente": "Daniel",
            "produto_cliente": "Notebook Gamer",
            "quantidade": 1
        })
    
    assert response.status_code == 201
    data = response.json()
    assert data["nome_cliente"] == "Daniel"
    assert data["produto_cliente"] == "Notebook Gamer"
    assert data["status"] == "PENDENTE"
    assert "id" in data
    
    # Verifica se as funções de fila foram chamadas
    mock_rabbitmq.assert_called_once()
    mock_kafka.assert_called_once()

@pytest.mark.asyncio
async def test_list_orders():
    # Insere um pedido manual para testar a listagem
    await ordem_pedidos.insert_one({
        "id": "12345",
        "nome_cliente": "Cauan",
        "produto_cliente": "Passe de Batalha",
        "quantidade": 2,
        "status": "PENDENTE"
    })

    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/orders")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["produto_cliente"] == "Passe de Batalha"