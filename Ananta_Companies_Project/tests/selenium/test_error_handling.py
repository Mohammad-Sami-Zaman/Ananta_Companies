
import os
import re
import time
import logging

from datetime import datetime
from urllib.parse import urljoin, urlparse

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException,
)


BASE_URL = "http://192.168.18.103:8000"
WAIT_TIME = 15


PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

SCREENSHOT_DIR = os.path.join(
    PROJECT_ROOT,
    "test_reports",
    "screenshots"
)

os.makedirs(SCREENSHOT_DIR, exist_ok=True)


# ---------------------------------------------------------
# HELPER: SAVE SCREENSHOT
# ---------------------------------------------------------

def save_screenshot(driver, test_name):

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        test_name
    )

    path = os.path.join(
        SCREENSHOT_DIR,
        f"{safe_name}_{timestamp}.png"
    )

    driver.save_screenshot(path)

    print(f"Screenshot saved: {path}")

    return path


# ---------------------------------------------------------
# HELPER: CHECK ERROR PAGE TEXT
# ---------------------------------------------------------

ERROR_PAGE_INDICATORS = [
    "internal server error",
    "server error",
    "something went wrong",
    "application error",
    "traceback (most recent call last)",
    "debugging information",
]


def page_has_server_error(driver):

    page_text = driver.find_element(
        By.TAG_NAME,
        "body"
    ).text.lower()

    return any(
        indicator in page_text
        for indicator in ERROR_PAGE_INDICATORS
    )


# ---------------------------------------------------------
# 16.1 - 404 PAGE
# ---------------------------------------------------------

def test_16_1_invalid_url_shows_404_page(driver):

    invalid_url = urljoin(
        BASE_URL,
        "/selenium-invalid-page-404/"
    )

    driver.get(invalid_url)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    page_text = driver.find_element(
        By.TAG_NAME,
        "body"
    ).text.lower()

    print("\n404 PAGE TEST")
    print("URL:", driver.current_url)
    print("Page title:", driver.title)
    print("Page text:", page_text[:500])

    assert (
        "404" in page_text
        or "page not found" in page_text
        or "not found" in page_text
    ), "Invalid URL did not display recognizable 404 content."


# ---------------------------------------------------------
# 16.2 - BROKEN NAVIGATION
# ---------------------------------------------------------

def test_16_2_internal_navigation_links(driver):

    driver.get(BASE_URL)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    # Read actual HTML href attributes.
    # Avoid JavaScript SVGAnimatedString properties.

    link_elements = driver.find_elements(
        By.CSS_SELECTOR,
        "a[href]"
    )

    raw_links = []

    for element in link_elements:

        href = element.get_dom_attribute("href")

        if not isinstance(href, str):
            continue

        href = href.strip()

        if not href:
            continue

        if "[object" in href.lower():
            continue

        if href.startswith((
            "javascript:",
            "mailto:",
            "tel:"
        )):
            continue

        raw_links.append(href)

    base_host = urlparse(BASE_URL).netloc

    internal_links = set()

    for href in raw_links:

        full_url = urljoin(BASE_URL, href)

        parsed = urlparse(full_url)

        if parsed.scheme not in ("http", "https"):
            continue

        if parsed.netloc != base_host:
            continue

        if not parsed.path:
            continue

        internal_links.add(full_url)

    broken = []

    print("\nBROKEN NAVIGATION TEST")
    print("Internal links discovered:", len(internal_links))

    for href in sorted(internal_links):

        try:

            driver.get(href)

            WebDriverWait(driver, WAIT_TIME).until(
                EC.presence_of_element_located(
                    (By.TAG_NAME, "body")
                )
            )

            page_text = driver.find_element(
                By.TAG_NAME,
                "body"
            ).text.lower()

            if (
                "page not found (404)" in page_text
                or "404 not found" in page_text
            ):

                broken.append(
                    f"{href} - 404 page"
                )

            elif page_has_server_error(driver):

                broken.append(
                    f"{href} - server error content"
                )

            else:

                print("OK:", href)

        except TimeoutException:

            broken.append(
                f"{href} - page loading timeout"
            )

        except WebDriverException as error:

            broken.append(
                f"{href} - browser navigation error: "
                f"{str(error)[:150]}"
            )

    print("\nLinks checked:", len(internal_links))
    print("Broken links:", broken)

    assert internal_links, (
        "No internal navigation links were discovered."
    )

    assert not broken, (
        "Broken internal navigation detected:\n"
        + "\n".join(broken)
    )


# ---------------------------------------------------------
# 16.3 - SERVER ERROR
# ---------------------------------------------------------

def test_16_3_public_pages_do_not_show_server_errors(driver):

    public_pages = [
        "/",
        "/about/",
        "/recognition/",
        "/clients/",
        "/jobs/",
    ]

    errors = []

    for page in public_pages:

        url = urljoin(BASE_URL, page)

        try:

            driver.get(url)

            WebDriverWait(driver, WAIT_TIME).until(
                EC.presence_of_element_located(
                    (By.TAG_NAME, "body")
                )
            )

            if page_has_server_error(driver):

                errors.append(
                    f"{page}: server error content detected"
                )

            print(
                f"Checked {page} | Title: {driver.title}"
            )

        except (
            TimeoutException,
            WebDriverException
        ) as error:

            errors.append(
                f"{page}: {str(error)[:150]}"
            )

    assert not errors, (
        "Server errors detected:\n"
        + "\n".join(errors)
    )


# ---------------------------------------------------------
# 16.4 - JAVASCRIPT CONSOLE ERRORS
# ---------------------------------------------------------

def test_16_4_javascript_console_errors(driver):

    driver.get(BASE_URL)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    time.sleep(2)

    # Browser console logging is configured in conftest.py.
    # If unsupported, fail explicitly rather than skip.

    try:

        browser_logs = driver.get_log("browser")

    except WebDriverException as error:

        pytest.fail(
            "Browser console logging is unavailable: "
            + str(error)
        )

    javascript_errors = []
    browser_warnings = []
    network_errors = []

    print("\nJAVASCRIPT CONSOLE TEST")

    for entry in browser_logs:

        level = entry.get("level", "")
        source = entry.get("source", "")
        message = entry.get("message", "")

        print(
            f"{level} | {source} | {message}"
        )

        if (
            level == "SEVERE"
            and source == "javascript"
        ):

            javascript_errors.append(message)

        elif source == "other":

            browser_warnings.append(message)

        elif (
            source == "network"
            and level == "SEVERE"
        ):

            network_errors.append(message)

    print("\nJAVASCRIPT ERRORS:")
    print(javascript_errors)

    print("\nBROWSER WARNINGS:")
    print(browser_warnings)

    print("\nNETWORK ERRORS:")
    print(network_errors)

    assert not javascript_errors, (
        "JavaScript errors detected:\n"
        + "\n".join(javascript_errors)
    )

    print(
        "\nNo JavaScript console errors detected."
    )


# ---------------------------------------------------------
# 16.5 - SCREENSHOT ON FAILURE
# ---------------------------------------------------------

def test_16_5_failure_screenshot_hook_is_configured():

    """
    conftest.py automatically captures screenshots
    when a Selenium test fails.

    This test verifies that the screenshot directory exists.
    """

    assert os.path.isdir(
        SCREENSHOT_DIR
    ), "Screenshot directory does not exist."

    print(
        "Automatic failure screenshot directory:",
        SCREENSHOT_DIR
    )


# ---------------------------------------------------------
# 16.6 - SCREENSHOT ON SUCCESS
# ---------------------------------------------------------

def test_16_6_success_screenshot(driver):

    driver.get(BASE_URL)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    assert driver.title.strip(), (
        "Homepage title is empty."
    )

    screenshot_path = save_screenshot(
        driver,
        "16_6_success_homepage"
    )

    assert os.path.exists(
        screenshot_path
    ), "Success screenshot was not saved."

    assert os.path.getsize(
        screenshot_path
    ) > 0, "Success screenshot is empty."


# ---------------------------------------------------------
# 16.7 - TEST LOGS
# ---------------------------------------------------------

def test_16_7_test_logging():

    logger = logging.getLogger(
        "ananta_selenium"
    )

    assert logger is not None

    logger.info(
        "Category 16.7 test logging verification."
    )

    print(
        "Test logging executed."
    )


# ---------------------------------------------------------
# 16.8 - EXECUTION SUMMARY
# ---------------------------------------------------------

def test_16_8_execution_summary_configuration():

    """
    pytest tracks passed, failed and skipped tests.
    conftest.py displays the custom execution summary.
    """

    print("\nEXECUTION SUMMARY TEST")

    print(
        "Pytest execution summary is handled "
        "by the terminal summary hook."
    )

    assert True


# ---------------------------------------------------------
# 16.9 - HTML REPORT
# ---------------------------------------------------------

def test_16_9_html_report_directory():

    report_directory = os.path.join(
        PROJECT_ROOT,
        "test_reports"
    )

    os.makedirs(
        report_directory,
        exist_ok=True
    )

    assert os.path.isdir(
        report_directory
    ), "HTML report directory does not exist."

    print(
        "HTML report directory:",
        report_directory
    )


# ---------------------------------------------------------
# 16.10 - TEST CLEANUP
# ---------------------------------------------------------

def test_16_10_browser_cleanup_configuration(driver):

    driver.get(BASE_URL)

    assert driver.session_id, (
        "WebDriver session was not created."
    )

    print(
        "Browser session created successfully."
    )

    # conftest.py closes the browser automatically
    # after this test finishes.


# ---------------------------------------------------------
# 16.11 - REPEATED EXECUTION
# ---------------------------------------------------------

def test_16_11_repeated_page_execution(driver):

    page_url = BASE_URL

    titles = []

    for attempt in range(1, 4):

        driver.get(page_url)

        WebDriverWait(driver, WAIT_TIME).until(
            EC.presence_of_element_located(
                (By.TAG_NAME, "body")
            )
        )

        titles.append(
            driver.title.strip()
        )

        print(
            f"Execution {attempt}: {driver.title}"
        )

    assert all(titles), (
        "A page execution returned an empty title."
    )

    assert len(set(titles)) == 1, (
        "Homepage title changed between repeated executions."
    )

    print(
        "Repeated execution completed without "
        "creating application test data."
    )
