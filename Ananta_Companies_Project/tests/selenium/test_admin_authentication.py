
import os
import uuid

from dataclasses import dataclass, field
from urllib.parse import urlparse

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"

WAIT_TIME = 15

LOGIN_URL = (
    f"{BASE_URL}/control-ajan/any-routes/admin_login/"
)

DASHBOARD_URL = (
    f"{BASE_URL}/control-ajan/any-routes/dashboard/"
)

LOGOUT_URL = (
    f"{BASE_URL}/control-ajan/any-routes/logout/"
)

HOME_URL = f"{BASE_URL}/"


# ============================================================
# TEST ACCOUNTS
# ============================================================

ENABLED_STAFF_USERNAME = "sami"


# ============================================================
# TEST CREDENTIAL CLASS
# ============================================================

@dataclass(repr=False)
class AdminCredentials:

    username: str
    password: str = field(repr=False)


# ============================================================
# TEST CREDENTIAL FIXTURE
# ============================================================

@pytest.fixture
def admin_credentials():

    password = os.getenv("ADMIN_TEST_PASSWORD")

    if not password:

        pytest.skip(
            "ADMIN_TEST_PASSWORD is not configured."
        )

    return AdminCredentials(
        username=ENABLED_STAFF_USERNAME,
        password=password
    )


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def open_login_page(driver):

    driver.get(LOGIN_URL)

    WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        EC.visibility_of_element_located(
            (By.ID, "username")
        )
    )


def submit_login(driver, username, password):

    username_field = WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        EC.visibility_of_element_located(
            (By.ID, "username")
        )
    )

    password_field = driver.find_element(
        By.ID,
        "password"
    )

    username_field.clear()
    username_field.send_keys(username)

    password_field.clear()
    password_field.send_keys(password)

    login_button = driver.find_element(
        By.CSS_SELECTOR,
        ".login-button"
    )

    login_button.click()


# ============================================================
# SUBMIT LOGIN AND WAIT FOR SERVER RESPONSE
# ============================================================

def submit_login_and_wait(driver, username, password):

    # Store the current page body.
    old_body = driver.find_element(
        By.TAG_NAME,
        "body"
    )

    # Submit the login form.
    submit_login(
        driver,
        username,
        password
    )

    # Wait until the old page is replaced.
    WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        EC.staleness_of(old_body)
    )

    # Wait for the new page's error message.
    return wait_for_login_error(driver)


# ============================================================
# PAGE DETECTION FUNCTIONS
# ============================================================

def is_login_page(driver):

    current_path = urlparse(
        driver.current_url
    ).path.rstrip("/")

    return current_path.endswith(
        "/admin_login"
    )


def is_dashboard_page(driver):

    current_path = urlparse(
        driver.current_url
    ).path.rstrip("/")

    # Method 1: Dashboard URL.
    if current_path.endswith("/dashboard"):
        return True

    # Method 2: Dashboard rendered at homepage.
    try:

        if driver.title.strip() != "Admin Dashboard":
            return False

        body_text = driver.find_element(
            By.TAG_NAME,
            "body"
        ).text

        return (
            "Welcome back," in body_text
            and
            "Manage your website content from this control panel."
            in body_text
        )

    except StaleElementReferenceException:

        return False


# ============================================================
# LOGIN ERROR FUNCTIONS
# ============================================================

def get_login_error(driver):

    try:

        errors = driver.find_elements(
            By.CSS_SELECTOR,
            ".login-error"
        )

        for error in errors:

            if error.is_displayed():

                message = error.text.strip()

                if message:
                    return message

    except StaleElementReferenceException:

        return ""

    return ""


def wait_for_login_error(driver):

    def error_is_visible(d):

        try:

            errors = d.find_elements(
                By.CSS_SELECTOR,
                ".login-error"
            )

            for error in errors:

                if error.is_displayed():

                    message = error.text.strip()

                    if message:
                        return message

        except StaleElementReferenceException:

            return False

        return False

    return WebDriverWait(
        driver,
        WAIT_TIME
    ).until(error_is_visible)


# ============================================================
# WAIT FOR AN ACTUAL LOGIN RESULT
# ============================================================

def wait_for_login_result(driver):

    def authentication_result_ready(d):

        # Successful login.
        if is_dashboard_page(d):
            return "dashboard"

        # Failed login.
        try:

            errors = d.find_elements(
                By.CSS_SELECTOR,
                ".login-error"
            )

            for error in errors:

                if error.is_displayed():

                    message = error.text.strip()

                    if message:
                        return "login_error"

        except StaleElementReferenceException:

            return False

        return False

    try:

        return WebDriverWait(
            driver,
            WAIT_TIME
        ).until(authentication_result_ready)

    except TimeoutException:

        print("\n========== LOGIN DIAGNOSTICS ==========")

        print("Current URL:", driver.current_url)

        print("Page title:", driver.title)

        print("Login page:", is_login_page(driver))

        print("Dashboard page:", is_dashboard_page(driver))

        print("Login error:", get_login_error(driver))

        print("\nVisible page text:")

        try:

            print(
                driver.find_element(
                    By.TAG_NAME,
                    "body"
                ).text
            )

        except Exception:

            print("Could not retrieve page text.")

        print("\n========================================")

        raise


# ============================================================
# ADMIN LOGIN HELPER
# ============================================================

def login_as_admin(driver, credentials):

    open_login_page(driver)

    submit_login(
        driver,
        credentials.username,
        credentials.password
    )

    result = wait_for_login_result(driver)

    if result == "login_error":

        error = get_login_error(driver)

        pytest.fail(
            "Admin login failed. "
            f"Current URL: {driver.current_url}. "
            f"Login error: "
            f"{error or 'No error message displayed.'}"
        )

    assert result == "dashboard", (
        "Admin login did not reach the dashboard. "
        f"Current URL: {driver.current_url}"
    )

    assert is_dashboard_page(driver)

    return True


# ============================================================
# OTHER HELPER FUNCTIONS
# ============================================================

def make_unique_username():

    return (
        "selenium_invalid_"
        + uuid.uuid4().hex[:12]
    )


def wait_for_dashboard(driver):

    WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        lambda d: is_dashboard_page(d)
    )


def logout_admin(driver):

    driver.get(LOGOUT_URL)

    WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        lambda d: is_login_page(d)
    )


# ============================================================
# CATEGORY 7 — ADMINISTRATOR AUTHENTICATION TESTING
# ============================================================


# ------------------------------------------------------------
# 7.1 Admin login page
# ------------------------------------------------------------

def test_7_1_admin_login_page(driver):

    open_login_page(driver)

    assert is_login_page(driver)

    assert driver.find_element(
        By.ID,
        "username"
    ).is_displayed()

    assert driver.find_element(
        By.ID,
        "password"
    ).is_displayed()


# ------------------------------------------------------------
# 7.2 Login page title
# ------------------------------------------------------------

def test_7_2_login_page_title(driver):

    open_login_page(driver)

    assert driver.title == "Ananta Admin Login"


# ------------------------------------------------------------
# 7.3 Username field
# ------------------------------------------------------------

def test_7_3_username_field(driver):

    open_login_page(driver)

    username = driver.find_element(
        By.ID,
        "username"
    )

    assert username.is_displayed()

    assert username.is_enabled()

    assert username.get_attribute("name") == "username"


# ------------------------------------------------------------
# 7.4 Password field
# ------------------------------------------------------------

def test_7_4_password_field(driver):

    open_login_page(driver)

    password = driver.find_element(
        By.ID,
        "password"
    )

    assert password.is_displayed()

    assert password.is_enabled()

    assert password.get_attribute("name") == "password"


# ------------------------------------------------------------
# 7.5 Password masking
# ------------------------------------------------------------

def test_7_5_password_masking(driver):

    open_login_page(driver)

    password = driver.find_element(
        By.ID,
        "password"
    )

    assert password.get_attribute("type") == "password"

    password.send_keys("temporary-test-password")

    assert password.get_attribute("value") == (
        "temporary-test-password"
    )


# ------------------------------------------------------------
# 7.6 Valid login
# ------------------------------------------------------------

def test_7_6_valid_login(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    assert is_dashboard_page(driver)


# ------------------------------------------------------------
# 7.7 Invalid username
# ------------------------------------------------------------

def test_7_7_invalid_username(driver):

    open_login_page(driver)

    username = make_unique_username()

    submit_login(
        driver,
        username,
        "invalid-test-password"
    )

    result = wait_for_login_result(driver)

    assert result == "login_error"

    assert is_login_page(driver)

    error = get_login_error(driver)

    assert "Invalid username or password" in error


# ------------------------------------------------------------
# 7.8 Invalid password
# ------------------------------------------------------------

def test_7_8_invalid_password(
    driver,
    admin_credentials
):

    open_login_page(driver)

    submit_login(
        driver,
        admin_credentials.username,
        "DefinitelyWrongPassword123!"
    )

    result = wait_for_login_result(driver)

    assert result == "login_error"

    assert is_login_page(driver)

    error = get_login_error(driver)

    assert "Invalid username or password" in error


# ------------------------------------------------------------
# 7.9 Empty credentials
# ------------------------------------------------------------

def test_7_9_empty_credentials(driver):

    open_login_page(driver)

    username = driver.find_element(
        By.ID,
        "username"
    )

    password = driver.find_element(
        By.ID,
        "password"
    )

    assert username.get_attribute("required") is not None

    assert password.get_attribute("required") is not None

    assert username.get_attribute("value") == ""

    assert password.get_attribute("value") == ""

    form_validity = driver.execute_script(
        "return arguments[0].checkValidity();",
        username
    )

    assert form_validity is False


# ------------------------------------------------------------
# 7.10 Login error message
# ------------------------------------------------------------

def test_7_10_login_error_message(driver):

    open_login_page(driver)

    submit_login(
        driver,
        make_unique_username(),
        "wrong-password"
    )

    result = wait_for_login_result(driver)

    assert result == "login_error"

    error = get_login_error(driver)

    assert error != ""

    assert "Invalid username or password" in error


# ------------------------------------------------------------
# 7.11 Login button
# ------------------------------------------------------------

def test_7_11_login_button(driver):

    open_login_page(driver)

    button = driver.find_element(
        By.CSS_SELECTOR,
        ".login-button"
    )

    assert button.is_displayed()

    assert button.is_enabled()

    assert button.get_attribute("type") == "submit"

    username = driver.find_element(
        By.ID,
        "username"
    )

    password = driver.find_element(
        By.ID,
        "password"
    )

    username.send_keys(
        make_unique_username()
    )

    password.send_keys(
        "wrong-password"
    )

    button.click()

    result = wait_for_login_result(driver)

    assert result == "login_error"

    assert get_login_error(driver) != ""


# ------------------------------------------------------------
# 7.12 Multiple login attempts and account lockout
# ------------------------------------------------------------

def test_7_12_multiple_login_attempts(driver):

    open_login_page(driver)

    # Use the same unique username for every attempt.
    username = make_unique_username()

    # Expected messages.
    expected_messages = [
        "Invalid username or password",
        "Invalid username or password",
        "Your login has been locked",
    ]

    # --------------------------------------------------------
    # Submit three incorrect login attempts.
    # --------------------------------------------------------

    for attempt in range(1, 4):

        error_message = submit_login_and_wait(
            driver,
            username,
            "invalid-test-password"
        )

        print(
            f"\nLogin attempt {attempt}: {error_message}"
        )

        assert is_login_page(driver), (
            f"Attempt {attempt}: "
            "Browser did not remain on the login page."
        )

        expected_message = expected_messages[
            attempt - 1
        ]

        assert expected_message in error_message, (
            f"Attempt {attempt}: Unexpected login response. "
            f"Expected: {expected_message!r}. "
            f"Actual: {error_message!r}"
        )

    # --------------------------------------------------------
    # Verify that another attempt is blocked.
    # --------------------------------------------------------

    error_message = submit_login_and_wait(
        driver,
        username,
        "invalid-test-password"
    )

    print(
        "\nLogin attempt 4 (during lockout):",
        error_message
    )

    assert (
        "Please wait 10 seconds" in error_message
    ), (
        "The fourth login attempt was not blocked. "
        f"Actual message: {error_message}"
    )

    assert is_login_page(driver)

    print(
        "\nSUCCESS: Three failed attempts triggered "
        "the lockout, and the fourth attempt was blocked."
    )


# ------------------------------------------------------------
# 7.13 Dashboard redirect
# ------------------------------------------------------------

def test_7_13_dashboard_redirect(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    assert is_dashboard_page(driver)

    assert driver.title == "Admin Dashboard"

    body_text = driver.find_element(
        By.TAG_NAME,
        "body"
    ).text

    assert "Welcome back," in body_text

    assert (
        "Manage your website content from this control panel."
        in body_text
    )


# ------------------------------------------------------------
# 7.14 Session persistence
# ------------------------------------------------------------

def test_7_14_session_persistence(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    driver.get(HOME_URL)

    assert urlparse(
        driver.current_url
    ).path == "/"

    driver.get(DASHBOARD_URL)

    wait_for_dashboard(driver)

    assert is_dashboard_page(driver)


# ------------------------------------------------------------
# 7.15 Page refresh
# ------------------------------------------------------------

def test_7_15_page_refresh(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    driver.refresh()

    wait_for_dashboard(driver)

    assert is_dashboard_page(driver)


# ------------------------------------------------------------
# 7.16 Logout
# ------------------------------------------------------------

def test_7_16_logout(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    logout_admin(driver)

    assert is_login_page(driver)


# ------------------------------------------------------------
# 7.17 Post-logout access
# ------------------------------------------------------------

def test_7_17_post_logout_access(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    logout_admin(driver)

    driver.get(DASHBOARD_URL)

    WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        lambda d: is_login_page(d)
    )

    assert is_login_page(driver)

    assert not is_dashboard_page(driver)


# ------------------------------------------------------------
# 7.18 Browser back after logout
# ------------------------------------------------------------

def test_7_18_browser_back_after_logout(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    logout_admin(driver)

    driver.back()

    driver.refresh()

    WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        lambda d: is_login_page(d)
    )

    assert is_login_page(driver)

    assert not is_dashboard_page(driver)


# ------------------------------------------------------------
# 7.19 Session invalidation after cookie removal
# ------------------------------------------------------------

def test_7_19_session_expiration(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    session_cookie = driver.get_cookie("sessionid")

    assert session_cookie is not None, (
        "Authenticated session cookie was not created."
    )

    driver.delete_cookie("sessionid")

    driver.get(DASHBOARD_URL)

    WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        lambda d: is_login_page(d)
    )

    assert is_login_page(driver)

    assert not is_dashboard_page(driver)
