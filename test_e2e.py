import json

import allure

from api_client import create_item, request_with_retries

_HEADERS = {"Accept": "application/json"}


@allure.title("E2E: создать -> получить -> список продавца -> статистика -> удалить -> 404")
def test_e2e_full_item_lifecycle(base_url, seller_id):
    stats = {"likes": 5, "viewCount": 10, "contacts": 2}

    with allure.step("POST /api/1/item -> создать объявление"):
        _, item_id = create_item(
            base_url,
            seller_id,
            name="E2E full flow",
            price=1500,
            statistics=stats,
        )
        allure.attach(
            item_id,
            name="item_id",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("GET /api/1/item/{id} -> карточка обьявления"):
        r_item = request_with_retries(
            "GET",
            f"{base_url}/api/1/item/{item_id}",
            headers=_HEADERS,
        )
        assert r_item.status_code == 200, r_item.text
        payload = r_item.json()
        allure.attach(
            json.dumps(payload, ensure_ascii=False, indent=2),
            name="item_response.json",
            attachment_type=allure.attachment_type.JSON,
        )
        assert payload[0]["sellerId"] == seller_id
        assert payload[0]["name"] == "E2E full flow"

    with allure.step("GET /api/1/{sellerId}/item -> список обьявлений продавца"):
        r_list = request_with_retries(
            "GET",
            f"{base_url}/api/1/{seller_id}/item",
            headers=_HEADERS,
        )
        assert r_list.status_code == 200
        ids = {x["id"] for x in r_list.json()}
        assert item_id in ids

    with allure.step("GET /api/1/statistic/{id} -> статистика"):
        r_stat = request_with_retries(
            "GET",
            f"{base_url}/api/1/statistic/{item_id}",
            headers=_HEADERS,
        )
        assert r_stat.status_code == 200
        s0 = r_stat.json()[0]
        assert s0["likes"] == stats["likes"]
        assert s0["viewCount"] == stats["viewCount"]
        assert s0["contacts"] == stats["contacts"]

    with allure.step("DELETE /api/2/item/{id} -> удалить обьявление"):
        r_del = request_with_retries(
            "DELETE",
            f"{base_url}/api/2/item/{item_id}",
            headers=_HEADERS,
        )
        assert r_del.status_code == 200

    with allure.step("GET /api/1/item/{id} -> обьявление недоступно после удаления"):
        r_gone = request_with_retries(
            "GET",
            f"{base_url}/api/1/item/{item_id}",
            headers=_HEADERS,
        )
        assert r_gone.status_code == 404


@allure.title("сценарий «создать и прочитать»")
def test_e2e_minimal_create_and_read(base_url, seller_id):
    with allure.step("Создать объявление"):
        _, item_id = create_item(
            base_url,
            seller_id,
            name="E2E minimal",
            price=99,
        )
    with allure.step("Прочитать по айди"):
        r = request_with_retries(
            "GET",
            f"{base_url}/api/1/item/{item_id}",
            headers=_HEADERS,
        )
        assert r.status_code == 200
        assert r.json()[0]["id"] == item_id
