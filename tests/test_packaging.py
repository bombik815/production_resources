import pytest
from httpx import AsyncClient

PRODUCTS = "/api/v1/products"
PACKAGING_MATERIALS = "/api/v1/packaging-materials"


async def _setup(client: AsyncClient, suffix: str = "") -> str:
    product = await client.post(
        PRODUCTS, json={"name": f"PKG Product {suffix}"}
    )
    return product.json()["id"]


@pytest.mark.asyncio
async def test_create_packaging_material(client: AsyncClient) -> None:
    product_id = await _setup(client, "create")
    resp = await client.post(
        f"/api/v1/products/{product_id}/packaging-materials",
        json={"code": "CRDB", "name": "Cardboard", "quantity_per_1000_pieces": 100.0},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["code"] == "CRDB"
    assert data["name"] == "Cardboard"
    assert data["quantity_per_1000_pieces"] == 100.0
    assert data["product_id"] == product_id


@pytest.mark.asyncio
async def test_list_packaging_materials(client: AsyncClient) -> None:
    product_id = await _setup(client, "list")
    await client.post(
        f"/api/v1/products/{product_id}/packaging-materials",
        json={"code": "PLST", "name": "Plastic", "quantity_per_1000_pieces": 50.0},
    )
    resp = await client.get(f"/api/v1/products/{product_id}/packaging-materials")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_create_packaging_material_conflict(client: AsyncClient) -> None:
    product_id = await _setup(client, "conflict")
    await client.post(
        f"/api/v1/products/{product_id}/packaging-materials",
        json={"code": "GLSS", "name": "Glass", "quantity_per_1000_pieces": 20.0},
    )
    resp = await client.post(
        f"/api/v1/products/{product_id}/packaging-materials",
        json={"code": "GLSS", "name": "Glass", "quantity_per_1000_pieces": 20.0},
    )
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_create_packaging_material_invalid_product(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/products/00000000-0000-0000-0000-000000000000/packaging-materials",
        json={"code": "PPR", "name": "Paper", "quantity_per_1000_pieces": 10.0},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_create_packaging_material_blank_code(client: AsyncClient) -> None:
    product_id = await _setup(client, "blank")
    resp = await client.post(
        f"/api/v1/products/{product_id}/packaging-materials",
        json={"code": "   ", "name": "Invalid", "quantity_per_1000_pieces": 10.0},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_packaging_material_zero_quantity(client: AsyncClient) -> None:
    product_id = await _setup(client, "zerqty")
    resp = await client.post(
        f"/api/v1/products/{product_id}/packaging-materials",
        json={"code": "MTL", "name": "Metal", "quantity_per_1000_pieces": 0},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_update_packaging_material(client: AsyncClient) -> None:
    product_id = await _setup(client, "update")
    create = await client.post(
        f"/api/v1/products/{product_id}/packaging-materials",
        json={"code": "WOOD", "name": "Wood", "quantity_per_1000_pieces": 5.0},
    )
    pkg_id = create.json()["id"]
    resp = await client.put(f"{PACKAGING_MATERIALS}/{pkg_id}", json={"quantity_per_1000_pieces": 10.0})
    assert resp.status_code == 200
    assert resp.json()["quantity_per_1000_pieces"] == 10.0


@pytest.mark.asyncio
async def test_delete_packaging_material(client: AsyncClient) -> None:
    product_id = await _setup(client, "delete")
    create = await client.post(
        f"/api/v1/products/{product_id}/packaging-materials",
        json={"code": "FOAM", "name": "Foam", "quantity_per_1000_pieces": 3.0},
    )
    pkg_id = create.json()["id"]
    assert (await client.delete(f"{PACKAGING_MATERIALS}/{pkg_id}")).status_code == 204
    assert (await client.delete(f"{PACKAGING_MATERIALS}/{pkg_id}")).status_code == 404
