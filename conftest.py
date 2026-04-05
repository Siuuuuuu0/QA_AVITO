import os

import pytest
from dotenv import load_dotenv


@pytest.fixture(scope="session")
def base_url():
    load_dotenv()
    return os.getenv("API_BASE_URL")


@pytest.fixture
def seller_id():
    import random

    return random.randint(111_111, 999_999)


def pytest_sessionfinish(session, exitstatus) -> None:
    alluredir = getattr(session.config.option, "allure_report_dir", None)
    if not alluredir:
        return
    os.makedirs(alluredir, exist_ok=True)
    base = os.getenv("API_BASE_URL")
    path = os.path.join(alluredir, "environment.properties")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"Base.URL={base}\n")
