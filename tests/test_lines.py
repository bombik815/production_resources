import pytest
from httpx import AsyncClient

BASE = "/api/v1/lines"


@pytest.mark.asyncio
async def test_create_line_happy(client: AsyncClient) -> None:
    resp = await client.post(BASE, json={"name": "Line Alpha"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Line Alpha"
    assert "id" in data


@pytest.mark.asyncio
async def test_list_lines(client: AsyncClient) -> None:
    await client.post(BASE, json={"name": "Line List Test"})
    resp = await client.get(BASE)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_get_line_by_id(client: AsyncClient) -> None:
    create = await client.post(BASE, json={"name": "Line GetById"})
    line_id = create.json()["id"]
    resp = await client.get(f"{BASE}/{line_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == line_id


@pytest.mark.asyncio
async def test_get_line_not_found(client: AsyncClient) -> None:
    resp = await client.get(f"{BASE}/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_create_line_conflict(client: AsyncClient) -> None:
    await client.post(BASE, json={"name": "Line Conflict"})
    resp = await client.post(BASE, json={"name": "Line Conflict"})
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_create_line_blank_name(client: AsyncClient) -> None:
    resp = await client.post(BASE, json={"name": "   "})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_update_line(client: AsyncClient) -> None:
    create = await client.post(BASE, json={"name": "Line Before Update"})
    line_id = create.json()["id"]
    resp = await client.put(f"{BASE}/{line_id}", json={"name": "Line After Update"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Line After Update"


@pytest.mark.asyncio
async def test_update_line_not_found(client: AsyncClient) -> None:
    resp = await client.put(f"{BASE}/00000000-0000-0000-0000-000000000000", json={"name": "Ghost"})
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_line(client: AsyncClient) -> None:
    create = await client.post(BASE, json={"name": "Line To Delete"})
    line_id = create.json()["id"]
    resp = await client.delete(f"{BASE}/{line_id}")
    assert resp.status_code == 204
    resp2 = await client.get(f"{BASE}/{line_id}")
    assert resp2.status_code == 404


@pytest.mark.asyncio
async def test_delete_line_not_found(client: AsyncClient) -> None:
    resp = await client.delete(f"{BASE}/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404
