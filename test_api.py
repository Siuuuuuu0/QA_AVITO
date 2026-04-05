import uuid

import allure

from api_client import create_item, parse_item_id_from_create_response, request_with_retries

_HEADERS = {"Accept": "application/json"}


@allure.title("Создать объявление и получить по id")
def test_create_get_item_e2e(base_url, seller_id):
    _, item_id = create_item(
        base_url,
        seller_id,
        name="E2E объявление",
        price=5000,
    )
    r = request_with_retries(
        "GET",
        f"{base_url}/api/1/item/{item_id}",
        headers=_HEADERS,
    )
    assert r.status_code == 200, r.text
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    item = data[0]
    assert item["id"] == item_id
    assert item["sellerId"] == seller_id
    assert item["name"] == "E2E объявление"
    assert item["price"] == 5000
    assert "statistics" in item
    for k in ("likes", "viewCount", "contacts"):
        assert k in item["statistics"]


@allure.title("Список объявлений по sellerId")
def test_get_items_by_seller(base_url, seller_id):
    _, first = create_item(base_url, seller_id, name="Seller list A", price=100)
    _, second = create_item(base_url, seller_id, name="Seller list B", price=200)
    r = request_with_retries(
        "GET",
        f"{base_url}/api/1/{seller_id}/item",
        headers=_HEADERS,
    )
    assert r.status_code == 200, r.text
    items = r.json()
    assert isinstance(items, list)
    ids = {x["id"] for x in items}
    assert first in ids and second in ids
    for x in items:
        if x["id"] in (first, second):
            assert x["sellerId"] == seller_id


@allure.title("Статистика по item id")
def test_get_statistic_by_item_id(base_url, seller_id):
    _, item_id = create_item(
        base_url,
        seller_id,
        name="Stats check",
        price=300,
        statistics={"likes": 2, "viewCount": 3, "contacts": 4},
    )
    r = request_with_retries(
        "GET",
        f"{base_url}/api/1/statistic/{item_id}",
        headers=_HEADERS,
    )
    assert r.status_code == 200, r.text
    stats = r.json()
    assert isinstance(stats, list)
    assert len(stats) >= 1
    s0 = stats[0]
    assert s0["likes"] == 2
    assert s0["viewCount"] == 3
    assert s0["contacts"] == 4


@allure.title("GET несуществующего объявлени")
def test_get_item_not_found(base_url):
    missing = str(uuid.uuid4())
    r = request_with_retries(
        "GET",
        f"{base_url}/api/1/item/{missing}",
        headers=_HEADERS,
    )
    assert r.status_code == 404


@allure.title("Нулевая статистикf")
def test_create_validation_zero_statistics_rejected(base_url, seller_id):
    body = {
        "sellerId": seller_id,
        "name": "Zero stats",
        "price": 100,
        "statistics": {"likes": 0, "viewCount": 0, "contacts": 0},
    }
    r = request_with_retries(
        "POST",
        f"{base_url}/api/1/item",
        headers={**_HEADERS, "Content-Type": "application/json"},
        json=body,
    )
    assert r.status_code == 400


@allure.title("Отсутствует name")
def test_create_validation_missing_name(base_url, seller_id):
    r = request_with_retries(
        "POST",
        f"{base_url}/api/1/item",
        headers={**_HEADERS, "Content-Type": "application/json"},
        json={
            "sellerId": seller_id,
            "price": 100,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        },
    )
    assert r.status_code == 400


@allure.title("POST не идемпотентен, два разных id")
def test_post_not_idempotent_two_creates_two_ids(base_url, seller_id):
    payload = {
        "sellerId": seller_id,
        "name": "Same payload",
        "price": 777,
        "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
    }
    r1 = request_with_retries(
        "POST",
        f"{base_url}/api/1/item",
        headers={**_HEADERS, "Content-Type": "application/json"},
        json=payload,
    )
    r2 = request_with_retries(
        "POST",
        f"{base_url}/api/1/item",
        headers={**_HEADERS, "Content-Type": "application/json"},
        json=payload,
    )
    assert r1.status_code == 200 and r2.status_code == 200
    id1 = parse_item_id_from_create_response(r1.json())
    id2 = parse_item_id_from_create_response(r2.json())
    assert id1 != id2


@allure.title("Ответ GET")
def test_response_json_content_type(base_url, seller_id):
    _, item_id = create_item(base_url, seller_id, name="Content-Type", price=10)
    r = request_with_retries(
        "GET",
        f"{base_url}/api/1/item/{item_id}",
        headers=_HEADERS,
    )
    assert r.status_code == 200
    ct = r.headers.get("Content-Type", "")
    assert "application/json" in ct.lower()


@allure.title("DELETE объявления")
def test_delete_item_returns_ok(base_url, seller_id):
    _, item_id = create_item(base_url, seller_id, name="To delete", price=50)
    r = request_with_retries(
        "DELETE",
        f"{base_url}/api/2/item/{item_id}",
        headers=_HEADERS,
    )
    assert r.status_code == 200


@allure.title("После DELETE, GET")
def test_get_item_after_delete_not_found(base_url, seller_id):
    _, item_id = create_item(base_url, seller_id, name="Deleted", price=50)
    d = request_with_retries(
        "DELETE",
        f"{base_url}/api/2/item/{item_id}",
        headers=_HEADERS,
    )
    assert d.status_code == 200
    g = request_with_retries(
        "GET",
        f"{base_url}/api/1/item/{item_id}",
        headers=_HEADERS,
    )
    assert g.status_code == 404
