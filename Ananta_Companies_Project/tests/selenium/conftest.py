
import pytest
from selenium import webdriver


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()

    options.add_argument("--start-maximized")

    # Enable Chrome browser console logs.
    options.set_capability(
        "goog:loggingPrefs",
        {"browser": "ALL"}
    )

    browser = webdriver.Chrome(options=options)

    yield browser

    browser.quit()
