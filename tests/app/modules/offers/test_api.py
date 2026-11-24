import uuid
from typing import Any

import pytest
from httpx import AsyncClient

URL = "/api/v1/offers"


async def create_offer(client: AsyncClient, **overrides: object) -> dict[str, Any]:
    defaults: dict[str, object] = {
        "title": "Backend",
        "url": "https://firma.pl/oferta",
        "description": "Opis oferty",
        "requirements": [
            {"name": "SQL", "importance": "nice"},
            {"name": "Angular", "importance": "must"},
        ],
    }
    payload = defaults | overrides
    response = await client.post(URL, json=payload)
    assert response.status_code == 201, response.text
    data: dict[str, Any] = response.json()
    return data


async def test_create_offer_returns_201_with_camel_case_fields(client: AsyncClient) -> None:
    # WHEN
    response = await client.post(
        URL,
        json={
            "title": "  Backend ",
            "url": "https://firma.pl/oferta",
            "description": "Opis oferty",
            "requirements": [
                {"name": "SQL", "importance": "nice"},
                {"name": "Angular", "importance": "must"},
            ],
        },
    )

    # THEN
    assert response.status_code == 201
    data = response.json()
    assert data == {
        "id": data["id"],
        "title": "Backend",
        "url": "https://firma.pl/oferta",
        "description": "Opis oferty",
        "createdAt": data["createdAt"],
        "requirements": [
            {"id": data["requirements"][0]["id"], "name": "Angular", "importance": "must"},
            {"id": data["requirements"][1]["id"], "name": "SQL", "importance": "nice"},
        ],
    }
    uuid.UUID(data["id"])
    uuid.UUID(data["requirements"][0]["id"])
    uuid.UUID(data["requirements"][1]["id"])


async def test_get_offer_returns_the_offer(client: AsyncClient) -> None:
    # GIVEN
    offer = await create_offer(client)

    # WHEN
    response = await client.get(f"{URL}/{offer['id']}")

    # THEN
    assert response.status_code == 200
    assert response.json() == offer


async def test_list_offers_is_empty_then_contains_the_created_offer(client: AsyncClient) -> None:
    # GIVEN
    assert (await client.get(URL)).json() == []
    offer = await create_offer(client)

    # WHEN
    response = await client.get(URL)

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == offer["id"]


async def test_get_unknown_offer_returns_404(client: AsyncClient) -> None:
    # WHEN
    response = await client.get(f"{URL}/{uuid.uuid4()}")

    # THEN
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


async def test_patch_unknown_offer_returns_404(client: AsyncClient) -> None:
    # WHEN
    response = await client.patch(f"{URL}/{uuid.uuid4()}", json={"title": "Nowy"})

    # THEN
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


async def test_delete_unknown_offer_returns_404(client: AsyncClient) -> None:
    # WHEN
    response = await client.delete(f"{URL}/{uuid.uuid4()}")

    # THEN
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


async def test_patch_changes_only_sent_fields(client: AsyncClient) -> None:
    # GIVEN
    offer = await create_offer(client)

    # WHEN
    response = await client.patch(f"{URL}/{offer['id']}", json={"title": "Nowy"})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Nowy"
    assert data["url"] == offer["url"]
    assert data["description"] == offer["description"]
    assert [item["name"] for item in data["requirements"]] == ["Angular", "SQL"]


async def test_patch_replaces_requirements(client: AsyncClient) -> None:
    # GIVEN
    offer = await create_offer(client)

    # WHEN
    response = await client.patch(
        f"{URL}/{offer['id']}",
        json={"requirements": [{"name": "Docker", "importance": "must"}]},
    )

    # THEN
    assert response.status_code == 200
    requirements = response.json()["requirements"]
    assert [item["name"] for item in requirements] == ["Docker"]
    assert requirements[0]["importance"] == "must"
    assert requirements[0]["id"] != offer["requirements"][0]["id"]


async def test_delete_offer_then_get_returns_404(client: AsyncClient) -> None:
    # GIVEN
    offer = await create_offer(client)

    # WHEN
    delete_response = await client.delete(f"{URL}/{offer['id']}")

    # THEN
    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert (await client.get(f"{URL}/{offer['id']}")).status_code == 404


async def test_create_offer_without_url_returns_422(client: AsyncClient) -> None:
    # WHEN
    response = await client.post(
        URL,
        json={"title": "Backend", "description": "Opis oferty"},
    )

    # THEN
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == "url"


async def test_create_offer_with_invalid_url_returns_422(client: AsyncClient) -> None:
    # WHEN
    response = await client.post(
        URL,
        json={"title": "Backend", "url": "nie-adres", "description": "Opis oferty"},
    )

    # THEN
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == "url"


async def test_duplicate_titles_are_allowed(client: AsyncClient) -> None:
    # WHEN
    first = await create_offer(client, title="Backend")
    second = await create_offer(client, title="Backend")

    # THEN
    assert first["id"] != second["id"]
    assert first["title"] == second["title"] == "Backend"


@pytest.mark.parametrize("field", ["title", "url", "description", "requirements"])
async def test_patch_with_null_in_required_field_returns_422(
    client: AsyncClient,
    field: str,
) -> None:
    # GIVEN
    offer = await create_offer(client)

    # WHEN
    response = await client.patch(f"{URL}/{offer['id']}", json={field: None})

    # THEN
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == field


async def test_patch_with_more_than_50_requirements_returns_422(client: AsyncClient) -> None:
    # GIVEN
    offer = await create_offer(client)
    requirements = [{"name": f"Skill{i}", "importance": "nice"} for i in range(51)]

    # WHEN
    response = await client.patch(f"{URL}/{offer['id']}", json={"requirements": requirements})

    # THEN
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == "requirements"
