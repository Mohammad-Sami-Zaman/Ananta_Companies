
import pytest

from urllib.parse import quote, urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


# =========================================================
# CONFIGURATION
# =========================================================

BASE_URL = "http://192.168.18.103:8000"
ADMIN_PREFIX = "/control-ajan/any-routes"
WAIT_TIME = 15

ADMIN_LOGIN_URL = f"{BASE_URL}{ADMIN_PREFIX}/admin_login/"
ADMIN_DASHBOARD_URL = f"{BASE_URL}{ADMIN_PREFIX}/dashboard/"


# =========================================================
# COMMON HELPER FUNCTIONS
# =========================================================

def wait_for_page(driver):
    """Wait until the browser has loaded the page body."""

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )


def open_url(driver, path):
    """Open a URL using the configured base address."""

    driver.get(f"{BASE_URL}{path}")
    wait_for_page(driver)


def is_login_page(driver):
    """Identify the custom admin login page."""

    return (
        len(driver.find_elements(By.NAME, "username")) > 0
        and len(driver.find_elements(By.NAME, "password")) > 0
    )


def login_admin(driver, credentials):
    """Log in using the existing admin_credentials fixture."""

    driver.get(ADMIN_LOGIN_URL)
    wait_for_page(driver)

    username = WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of_element_located((By.NAME, "username"))
    )

    password = driver.find_element(By.NAME, "password")

    username.clear()
    username.send_keys(credentials.username)

    password.clear()
    password.send_keys(credentials.password)

    driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: not is_login_page(d)
    )


def assert_no_javascript_alert(driver, test_name):
    """
    Detect and dismiss unexpected JavaScript alerts.

    An alert indicates that JavaScript may have executed.
    """

    try:
        alert = WebDriverWait(driver, 2).until(
            EC.alert_is_present()
        )

        alert_text = alert.text
        alert.accept()

        pytest.fail(
            f"SECURITY FAILURE ({test_name}): "
            f"Unexpected JavaScript alert appeared: {alert_text}"
        )

    except TimeoutException:
        pass


# =========================================================
# 12.1 - ANONYMOUS DASHBOARD ACCESS
# =========================================================

def test_12_1_anonymous_dashboard_access(driver):

    open_url(driver, f"{ADMIN_PREFIX}/dashboard/")

    assert is_login_page(driver), (
        "SECURITY FAILURE: Anonymous visitor can access "
        "the admin dashboard."
    )


# =========================================================
# 12.2 - ANONYMOUS CRUD ACCESS
# =========================================================

@pytest.mark.parametrize(
    "path",
    [
        f"{ADMIN_PREFIX}/jobs/",
        f"{ADMIN_PREFIX}/jobs/add/",
        f"{ADMIN_PREFIX}/applications/",
        f"{ADMIN_PREFIX}/applications/1/",
        f"{ADMIN_PREFIX}/news/",
        f"{ADMIN_PREFIX}/news/add/",
        f"{ADMIN_PREFIX}/recognition/",
        f"{ADMIN_PREFIX}/recognition/add/",
        f"{ADMIN_PREFIX}/activities/",
        f"{ADMIN_PREFIX}/activities/add/",
    ],
)
def test_12_2_anonymous_crud_access(driver, path):

    open_url(driver, path)

    assert is_login_page(driver), (
        f"SECURITY FAILURE: Anonymous visitor accessed "
        f"protected URL: {path}"
    )


# =========================================================
# 12.3 - DIRECT URL ACCESS TO APPLICATION RECORDS
# =========================================================

@pytest.mark.parametrize(
    "path",
    [
        f"{ADMIN_PREFIX}/applications/",
        f"{ADMIN_PREFIX}/applications/1/",
        f"{ADMIN_PREFIX}/applications/999999/",
    ],
)
def test_12_3_direct_application_url_access(driver, path):

    open_url(driver, path)

    assert is_login_page(driver), (
        f"SECURITY FAILURE: Anonymous visitor was not "
        f"redirected from protected application URL: {path}"
    )


# =========================================================
# 12.4 - LOGOUT PROTECTION
# =========================================================

def test_12_4_logout_protects_dashboard(driver, admin_credentials):

    login_admin(driver, admin_credentials)

    # Confirm that the administrator can access the dashboard.
    open_url(driver, f"{ADMIN_PREFIX}/dashboard/")

    assert not is_login_page(driver), (
        "Admin login failed: dashboard still shows the login form."
    )

    # Log out.
    open_url(driver, f"{ADMIN_PREFIX}/logout/")

    # Attempt to access the dashboard again.
    open_url(driver, f"{ADMIN_PREFIX}/dashboard/")

    assert is_login_page(driver), (
        "SECURITY FAILURE: Dashboard remains accessible "
        "after logout."
    )


# =========================================================
# 12.5 - SESSION COOKIE SECURITY
# =========================================================

def test_12_5_session_cookie_flags(driver, admin_credentials):

    login_admin(driver, admin_credentials)

    cookies = driver.get_cookies()

    session_cookie = next(
        (
            cookie for cookie in cookies
            if cookie["name"] == "sessionid"
        ),
        None
    )

    assert session_cookie is not None, (
        "Session cookie was not found after admin login."
    )

    assert session_cookie.get("httpOnly") is True, (
        "SECURITY FAILURE: sessionid cookie is not HttpOnly."
    )

    assert session_cookie.get("sameSite") in ("Lax", "Strict"), (
        "SECURITY WARNING: sessionid cookie does not use "
        "SameSite=Lax or SameSite=Strict."
    )

    # The current environment uses HTTP.
    # Secure=True should be verified after HTTPS deployment.


# =========================================================
# 12.6 - STORED XSS DISPLAY
# =========================================================

def test_12_6_stored_xss_display(driver, admin_credentials):
    """
    Submit an HTML/JavaScript payload through the recognition
    form and check whether it executes when displayed later.
    """

    login_admin(driver, admin_credentials)

    open_url(driver, f"{ADMIN_PREFIX}/recognition/add/")

    unique_marker = "SELENIUM_STORED_XSS_126"

    payload = (
        f'<img src=x onerror="alert(\'{unique_marker}\')">'
    )

    name_field = WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of_element_located((By.NAME, "name"))
    )

    description_field = driver.find_element(
        By.NAME,
        "description"
    )

    name_field.send_keys(unique_marker)
    description_field.send_keys(payload)

    driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    wait_for_page(driver)

    # Check execution immediately after submission.
    assert_no_javascript_alert(driver, "12.6")

    # Open the saved recognition records.
    open_url(driver, f"{ADMIN_PREFIX}/recognition/")

    assert_no_javascript_alert(driver, "12.6")

    page_source = driver.page_source

    assert unique_marker in page_source, (
        "The test recognition record was not found. "
        "Stored XSS result is inconclusive."
    )

    print(
        "Stored XSS: No JavaScript alert was triggered."
    )


# =========================================================
# 12.7 - REFLECTED XSS DISPLAY
# =========================================================

def test_12_7_reflected_xss_display(driver):
    """
    Preliminary reflected-XSS test using a query parameter.

    The homepage must actually reflect the parameter for
    this test to provide meaningful coverage.
    """

    unique_marker = "SELENIUM_REFLECTED_XSS_127"

    payload = (
        f'<img src=x onerror="alert(\'{unique_marker}\')">'
    )

    test_url = (
        f"{BASE_URL}/?q={quote(payload)}"
    )

    driver.get(test_url)

    wait_for_page(driver)

    assert_no_javascript_alert(driver, "12.7")

    page_source = driver.page_source

    if unique_marker not in page_source:
        pytest.skip(
            "Homepage does not reflect the supplied q parameter. "
            "Test another application input that is reflected."
        )

    print(
        "Reflected XSS: Parameter was reflected without "
        "triggering a JavaScript alert."
    )


# =========================================================
# 12.8 - PASSWORD VISIBILITY
# =========================================================

def test_12_8_admin_password_field_is_hidden(driver):

    open_url(driver, f"{ADMIN_PREFIX}/admin_login/")

    password_field = driver.find_element(
        By.NAME,
        "password"
    )

    assert password_field.get_attribute("type") == "password", (
        "SECURITY FAILURE: Admin password is displayed "
        "as visible text."
    )


# =========================================================
# 12.9 - SENSITIVE INFORMATION / CV EXPOSURE
# =========================================================

def test_12_9_anonymous_cv_access_is_blocked(driver):
    """
    Regression test for the previously observed public CV URL.

    The file previously returned HTTP 200 and application/pdf.
    """

    cv_path = "/media/job_applications/cv/tmpvj3kkynz.pdf"

    open_url(driver, cv_path)

    content_type = driver.execute_script(
        "return document.contentType;"
    )

    assert content_type != "application/pdf", (
        "SECURITY FAILURE: An anonymous visitor can open "
        "a job applicant's CV directly."
    )


# =========================================================
# 12.10 - BROWSER CONSOLE / JAVASCRIPT ERRORS
# =========================================================

def test_12_10_browser_console_errors(driver):
    """
    Monitor uncaught JavaScript errors and unhandled promise
    rejections during page loading.

    Uses Chrome DevTools Protocol.
    """

    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
                window.__selenium_js_errors = [];

                window.addEventListener("error", function(event) {
                    window.__selenium_js_errors.push(
                        event.message || "Unknown JavaScript error"
                    );
                });

                window.addEventListener(
                    "unhandledrejection",
                    function(event) {
                        window.__selenium_js_errors.push(
                            "Unhandled Promise rejection: " +
                            String(event.reason)
                        );
                    }
                );
            """
        }
    )

    open_url(driver, "/")

    errors = driver.execute_script(
        "return window.__selenium_js_errors || [];"
    )

    assert not errors, (
        "JavaScript errors detected in the browser:\n"
        + "\n".join(errors)
    )


# =========================================================
# 12.11 - MIXED CONTENT
# =========================================================

def test_12_11_mixed_content(driver):
    """
    Check whether an HTTPS page loads insecure HTTP resources.

    This test requires an HTTPS deployment.
    """

    parsed_url = urlparse(BASE_URL)

    if parsed_url.scheme != "https":
        pytest.skip(
            "Mixed-content testing requires HTTPS. "
            "The current BASE_URL uses HTTP."
        )

    open_url(driver, "/")

    insecure_resources = driver.execute_script("""
        const resources = performance.getEntriesByType("resource");

        return resources
            .map(resource => resource.name)
            .filter(url => url.startsWith("http://"));
    """)

    assert not insecure_resources, (
        "SECURITY FAILURE: HTTPS page loaded insecure HTTP "
        "resources:\n"
        + "\n".join(insecure_resources)
    )


# =========================================================
# 12.12 - EXTERNAL NAVIGATION SECURITY
# =========================================================

def test_12_12_external_navigation_security(driver):
    """
    Inspect external links on the homepage.

    External links opening a new tab should use noopener
    or noreferrer to reduce reverse-tabnabbing risk.
    """

    open_url(driver, "/")

    external_links = driver.find_elements(
        By.CSS_SELECTOR,
        "a[href]"
    )

    unsafe_links = []
    checked_external_links = []

    current_host = urlparse(BASE_URL).netloc

    for link in external_links:

        href = link.get_attribute("href")

        if not href:
            continue

        parsed_link = urlparse(href)

        if parsed_link.scheme not in ("http", "https"):
            continue

        if parsed_link.netloc == current_host:
            continue

        checked_external_links.append(href)

        target = link.get_attribute("target")

        rel = (
            link.get_attribute("rel") or ""
        ).lower().split()

        if target and target.lower() == "_blank":

            if (
                "noopener" not in rel
                and "noreferrer" not in rel
            ):
                unsafe_links.append(href)

    assert not unsafe_links, (
        "SECURITY FAILURE: External links opening new tabs "
        "are missing rel='noopener' or rel='noreferrer':\n"
        + "\n".join(unsafe_links)
    )

    print(
        f"External links checked: {len(checked_external_links)}"
    )
