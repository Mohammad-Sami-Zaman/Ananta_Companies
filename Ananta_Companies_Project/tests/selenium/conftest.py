
import os
import pytest
import logging

from dataclasses import dataclass
from datetime import datetime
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
# REPORT DIRECTORIES
# =========================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

SCREENSHOT_DIR = os.path.join(
    PROJECT_ROOT,
    "test_reports",
    "screenshots"
)

LOG_DIR = os.path.join(
    PROJECT_ROOT,
    "test_reports",
    "logs"
)

os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)


# =========================================================
# TEST LOGGING CONFIGURATION
# =========================================================

logger = logging.getLogger("ananta_selenium")

logger.setLevel(logging.INFO)

if not logger.handlers:

    file_handler = logging.FileHandler(
        os.path.join(
            LOG_DIR,
            "selenium_test.log"
        ),
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)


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

    logger.info("Chrome browser session started.")

    yield browser

    # -----------------------------------------------------
    # CLEANUP: CLOSE BROWSER
    # -----------------------------------------------------

    try:

        browser.quit()

        logger.info("Chrome browser session closed.")

    except Exception as error:

        logger.error(
            "Browser cleanup failed: %s",
            error
        )


# =========================================================
# 16.6 - AUTOMATIC SCREENSHOT ON FAILURE
# =========================================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    # Capture screenshot only when the test function fails.
    if report.when == "call" and report.failed:

        browser = item.funcargs.get("driver")

        if browser:

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            safe_name = "".join(
                character if character.isalnum() else "_"
                for character in item.name
            )

            screenshot_path = os.path.join(
                SCREENSHOT_DIR,
                f"FAILED_{safe_name}_{timestamp}.png"
            )

            try:

                screenshot_saved = browser.save_screenshot(
                    screenshot_path
                )

                if screenshot_saved:

                    logger.error(
                        "Failure screenshot saved: %s",
                        screenshot_path
                    )

                    report.sections.append(
                        (
                            "Failure screenshot",
                            screenshot_path
                        )
                    )

            except Exception as error:

                logger.error(
                    "Screenshot capture failed: %s",
                    error
                )


# =========================================================
# 16.8 - TEST RESULT LOGGING
# =========================================================

@pytest.hookimpl(trylast=True)
def pytest_runtest_logreport(report):

    if report.when == "call":

        logger.info(
            "TEST RESULT | %s | %s",
            report.nodeid,
            report.outcome.upper()
        )


# =========================================================
# 16.9 - EXECUTION SUMMARY
# =========================================================

def pytest_terminal_summary(
    terminalreporter,
    exitstatus,
    config
):

    passed = len(
        terminalreporter.stats.get("passed", [])
    )

    failed = len(
        terminalreporter.stats.get("failed", [])
    )

    skipped = len(
        terminalreporter.stats.get("skipped", [])
    )

    terminalreporter.write_sep(
        "=",
        "ANANTA SELENIUM EXECUTION SUMMARY"
    )

    terminalreporter.write_line(
        f"Passed : {passed}"
    )

    terminalreporter.write_line(
        f"Failed : {failed}"
    )

    terminalreporter.write_line(
        f"Skipped: {skipped}"
    )

    terminalreporter.write_line(
        f"Exit status: {exitstatus}"
    )
