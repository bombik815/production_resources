import pytest
from httpx import AsyncClient

PRODUCTS = "/api/v1/products"
BATCH_SIZES = "/api/v1/batch-sizes"


async def _setup(client: AsyncClient, suffix: str = "") -> str:
    product = await client.post(
        PRODUCTS, json={"name": f"BS Product {suffix}"}
    )
    return product.json()["id"]


@pytest.mark.asyncio
async def test_create_batch_size(client: AsyncClient) -> None:
    product_id = await _setup(client, "create")
    resp = await client.post(
        f"/api/v1/products/{product_id}/batch-sizes",
        json={"size": 250.0},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["size"] == 250.0
    assert data["product_id"] == product_id


@pytest.mark.asyncio
async def test_list_batch_sizes(client: AsyncClient) -> None:
    product_id = await _setup(client, "list")
    await client.post(f"/api/v1/products/{product_id}/batch-sizes", json={"size": 50.0})
    await client.post(f"/api/v1/products/{product_id}/batch-sizes", json={"size": 75.0})
    resp = await client.get(f"/api/v1/products/{product_id}/batch-sizes")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


@pytest.mark.asyncio
async def test_create_batch_size_conflict(client: AsyncClient) -> None:
    product_id = await _setup(client, "conflict")
    await client.post(f"/api/v1/products/{product_id}/batch-sizes", json={"size": 100.0})
    resp = await client.post(
        f"/api/v1/products/{product_id}/batch-sizes", json={"size": 100.0}
    )
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_create_batch_size_invalid_product(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/products/00000000-0000-0000-0000-000000000000/batch-sizes", json={"size": 10.0}
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_create_batch_size_negative(client: AsyncClient) -> None:
    product_id = await _setup(client, "negative")
    resp = await client.post(
        f"/api/v1/products/{product_id}/batch-sizes", json={"size": -5.0}
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_update_batch_size(client: AsyncClient) -> None:
    product_id = await _setup(client, "update")
    create = await client.post(
        f"/api/v1/products/{product_id}/batch-sizes", json={"size": 200.0}
    )
    bs_id = create.json()["id"]
    resp = await client.put(f"{BATCH_SIZES}/{bs_id}", json={"size": 210.0})
    assert resp.status_code == 200
    assert resp.json()["size"] == 210.0


@pytest.mark.asyncio
async def test_delete_batch_size(client: AsyncClient) -> None:
    product_id = await _setup(client, "delete")
    create = await client.post(
        f"/api/v1/products/{product_id}/batch-sizes", json={"size": 300.0}
    )
    bs_id = create.json()["id"]
    assert (await client.delete(f"{BATCH_SIZES}/{bs_id}")).status_code == 204
    assert (await client.delete(f"{BATCH_SIZES}/{bs_id}")).status_code == 404
