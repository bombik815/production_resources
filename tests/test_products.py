import pytest
from httpx import AsyncClient

PRODUCTS = "/api/v1/products"


@pytest.mark.asyncio
async def test_create_product_happy(client: AsyncClient) -> None:
    resp = await client.post(PRODUCTS, json={"name": "Product A"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Product A"
    assert "batch_sizes" in data
    assert "packaging_materials" in data


@pytest.mark.asyncio
async def test_get_product_with_nested(client: AsyncClient) -> None:
    create = await client.post(PRODUCTS, json={"name": "Product Nested"})
    product_id = create.json()["id"]
    # Add batch size
    await client.post(
        f"/api/v1/products/{product_id}/batch-sizes", json={"size": 100.0}
    )
    resp = await client.get(f"{PRODUCTS}/{product_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["batch_sizes"]) == 1
    assert data["batch_sizes"][0]["size"] == 100.0


@pytest.mark.asyncio
async def test_create_product_conflict(client: AsyncClient) -> None:
    await client.post(PRODUCTS, json={"name": "Dup Product"})
    resp = await client.post(PRODUCTS, json={"name": "Dup Product"})
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_get_product_not_found(client: AsyncClient) -> None:
    resp = await client.get(f"{PRODUCTS}/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_product(client: AsyncClient) -> None:
    create = await client.post(PRODUCTS, json={"name": "Product Delete Me"})
    product_id = create.json()["id"]
    resp = await client.delete(f"{PRODUCTS}/{product_id}")
    assert resp.status_code == 204
    assert (await client.get(f"{PRODUCTS}/{product_id}")).status_code == 404


@pytest.mark.asyncio
async def test_list_products(client: AsyncClient) -> None:
    resp = await client.get(PRODUCTS)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
