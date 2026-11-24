
import os
import pytest

from dataclasses import dataclass
from selenium import webdriver


# =========================================================
# ADMIN CREDENTIALS
# =========================================================

@dataclass
class AdminCredentials:
    username: str
    password: str


@pytest.fixture
def admin_credentials():

    password = os.getenv("ADMIN_TEST_PASSWORD")

    if not password:
        pytest.skip(
            "ADMIN_TEST_PASSWORD environment variable is not set."
        )

    return AdminCredentials(
        username="sami",
        password=password
    )


# =========================================================
# SELENIUM CHROME DRIVER
# =========================================================

@pytest.fixture
def driver():

    options = webdriver.ChromeOptions()

    options.add_argument("--start-maximized")

    # Enable Chrome browser console logs.
    options.set_capability(
        "goog:loggingPrefs",
        {"browser": "ALL"}
    )

    browser = webdriver.Chrome(
        options=options
    )

    yield browser

    browser.quit()
