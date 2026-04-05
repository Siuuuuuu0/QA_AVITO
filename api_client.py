import re
import time
from typing import Any, Optional

import requests

_UUID_IN_STATUS = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)


def request_with_retries(
    method: str,
    url: str,
    *,
    max_attempts: int = 4,
    backoff_sec: float = 2.0,
    timeout: int = 120,
    **kwargs: Any,
) -> requests.Response:
    last_exc: Optional[Exception] = None
    for attempt in range(1, max_attempts + 1):
        try:
            r = requests.request(method, url, timeout=timeout, **kwargs)
            if r.status_code == 504 and attempt < max_attempts:
                time.sleep(backoff_sec * attempt)
                continue
            return r
        except requests.RequestException as e:
            last_exc = e
            if attempt < max_attempts:
                time.sleep(backoff_sec * attempt)
            else:
                raise
    assert last_exc is not None
    raise last_exc


def parse_item_id_from_create_response(data: dict[str, Any]) -> str:
    status = data.get("status", "")
    m = _UUID_IN_STATUS.search(str(status))
    if not m:
        raise ValueError(f"Не удалось получить id из ответа: {data!r}")
    return m.group(0)


def create_item(
    base_url: str,
    seller_id: int,
    name: str,
    price: int,
    statistics: Optional[dict[str, int]] = None,
) -> tuple[requests.Response, str]:
    stats = statistics or {"likes": 1, "viewCount": 1, "contacts": 1}
    body = {
        "sellerId": seller_id,
        "name": name,
        "price": price,
        "statistics": stats,
    }
    r = request_with_retries(
        "POST",
        f"{base_url}/api/1/item",
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        json=body,
    )
    r.raise_for_status()
    data = r.json()
    item_id = parse_item_id_from_create_response(data)
    return r, item_id
