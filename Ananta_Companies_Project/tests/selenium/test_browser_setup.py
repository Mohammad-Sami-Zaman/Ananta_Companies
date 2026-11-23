
from selenium.webdriver.common.by import By


BASE_URL = "http://192.168.18.103:8000"


def test_chrome_opens_ananta_homepage(driver):

    # Open the Ananta Companies homepage.
    driver.get(BASE_URL)

    # Confirm that the browser reached the expected website.
    assert driver.current_url.startswith(BASE_URL)

    # Confirm that the page contains a body element.
    body = driver.find_element(By.TAG_NAME, "body")

    assert body is not None

    print("Ananta Companies homepage opened successfully.")
    print("Current URL:", driver.current_url)
    print("Page title:", driver.title)
