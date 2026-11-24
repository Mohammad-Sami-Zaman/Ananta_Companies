import os
import re
import tempfile
import time
import uuid
import urllib.error
import urllib.request
from urllib.parse import urlparse

import pytest
from selenium import webdriver
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = os.getenv("BASE_URL", "http://192.168.18.103:8000")
ADMIN_PREFIX = BASE_URL + "/control-ajan/any-routes/"

ADMIN_LOGIN_URL = ADMIN_PREFIX + "admin_login/"
ADMIN_LOGOUT_URL = ADMIN_PREFIX + "logout/"
ADMIN_JOBS_URL = ADMIN_PREFIX + "jobs/"
ADMIN_ADD_JOB_URL = ADMIN_PREFIX + "jobs/add/"
ADMIN_APPLICATIONS_URL = ADMIN_PREFIX + "applications/"
ADMIN_DETAIL_URL = ADMIN_PREFIX + "applications/{}/"

PUBLIC_JOBS_URL = BASE_URL + "/jobs/"
PUBLIC_JOB_DETAIL_URL = BASE_URL + "/jobs/{}/"
PUBLIC_APPLY_URL = BASE_URL + "/jobs/{}/apply/"

WAIT = 15

# Text that only appears on the admin detail page.
ADMIN_ONLY_MARKERS = [
    "Personal Information",
    "Curriculum Vitae",
    "Update Status",
    "View / Download CV",
]

# NOTE: the site's base.html keeps the browser address bar at "/" on every
# page that extends it. Only the standalone login page keeps its real URL.
# Because of that, these tests detect pages by their CONTENT, not by
# driver.current_url.


# ============================================================
# GENERIC HELPERS
# ============================================================

def wait(driver, timeout=WAIT):
    """
    WebDriverWait that tolerates the brief moment during a page change when
    old elements go stale or new ones are not there yet.
    """
    return WebDriverWait(
        driver,
        timeout,
        ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
    )


def body_text(driver):
    """Read the page text, retrying if the page changes underneath us."""
    for _ in range(5):
        try:
            return driver.find_element(By.TAG_NAME, "body").text
        except (StaleElementReferenceException, NoSuchElementException):
            time.sleep(0.3)
    return ""


def fill(driver, field_id, value):
    el = wait(driver).until(EC.visibility_of_element_located((By.ID, field_id)))
    el.clear()
    el.send_keys(value)


def click(driver, element):
    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});", element
    )
    wait(driver).until(lambda d: element.is_displayed() and element.is_enabled())
    time.sleep(0.2)
    element.click()


def http_get(url, cookies=None):
    """
    Plain HTTP GET with no browser.
    Returns (status, final_url, content_type, first_bytes).
    Redirects are followed, so a login redirect shows up in final_url.
    """
    headers = {}
    if cookies:
        headers["Cookie"] = "; ".join(f"{c['name']}={c['value']}" for c in cookies)

    request = urllib.request.Request(url, headers=headers)

    try:
        with urllib.request.urlopen(request, timeout=WAIT) as response:
            return (
                response.status,
                response.geturl(),
                response.headers.get("Content-Type", ""),
                response.read(2048),
            )
    except urllib.error.HTTPError as error:
        return error.code, url, error.headers.get("Content-Type", ""), error.read(2048)


def is_pdf(content_type, data):
    return data.startswith(b"%PDF") or "pdf" in content_type.lower()


# ============================================================
# AUTH HELPERS
# ============================================================

def on_login_page(driver):
    """The login page is standalone, so its form is a reliable marker."""
    try:
        return bool(
            driver.find_elements(By.NAME, "username")
            and driver.find_elements(By.NAME, "password")
        )
    except StaleElementReferenceException:
        return False


def redirected_to_login(driver):
    return on_login_page(driver)


def login_admin(driver, username, password):
    driver.get(ADMIN_LOGIN_URL)

    wait(driver).until(EC.visibility_of_element_located((By.NAME, "username")))

    user_field = driver.find_element(By.NAME, "username")
    pass_field = driver.find_element(By.NAME, "password")

    user_field.clear()
    user_field.send_keys(username)
    pass_field.clear()
    pass_field.send_keys(password)

    click(
        driver,
        driver.find_element(
            By.CSS_SELECTOR, "button[type='submit'], input[type='submit']"
        ),
    )

    try:
        wait(driver).until(lambda d: "Admin Dashboard" in body_text(d))
    except TimeoutException:
        raise AssertionError(
            "Admin login failed.\n"
            f"Username used : {username!r}\n"
            f"Password length: {len(password)}\n"
            f"Current URL   : {driver.current_url}\n"
            f"Page text     : {body_text(driver)[:400]!r}"
        )


def logout_admin(driver):
    driver.get(ADMIN_LOGOUT_URL)
    wait(driver).until(lambda d: on_login_page(d))


def assert_no_private_data(driver, ctx):
    """The page must not contain any of the seeded applicant's data."""
    text = body_text(driver)
    source = driver.page_source

    for key in ("name", "email", "phone", "address"):
        assert ctx[key] not in text and ctx[key] not in source, (
            f"SECURITY FAILURE: applicant {key} exposed at {driver.current_url}"
        )

    for marker in ADMIN_ONLY_MARKERS:
        assert marker not in text, (
            f"SECURITY FAILURE: admin-only content '{marker}' "
            f"visible at {driver.current_url}"
        )


# ============================================================
# TEST DATA SEEDING (once per module)
# ============================================================

def _seed_driver():
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1400,1000")
    return webdriver.Chrome(options=options)


def _create_job(driver, title):
    driver.get(ADMIN_ADD_JOB_URL)

    fill(driver, "id_title", title)
    fill(driver, "id_department", "Information Technology")
    fill(driver, "id_location", "Dhaka Bangladesh")
    fill(driver, "id_vacancy", "1")
    fill(driver, "id_salary", "Negotiable")
    fill(driver, "id_description", "Selenium category 10 test job.")
    fill(driver, "id_requirements", "Selenium testing.")

    click(
        driver,
        driver.find_element(
            By.CSS_SELECTOR,
            ".admin-form button[type='submit'], .admin-form input[type='submit']",
        ),
    )

    row = wait(driver).until(
        EC.presence_of_element_located(
            (By.XPATH, f"//table//tr[contains(., '{title}')]")
        )
    )

    for link in row.find_elements(By.CSS_SELECTOR, "a[href]"):
        match = re.search(r"/jobs/(\d+)/", urlparse(link.get_attribute("href")).path)
        if match:
            return int(match.group(1))

    raise AssertionError("Job created but its ID could not be found in the table.")


def _submit_application(driver, job_id, applicant):
    cv = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    cv.write(
        b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n"
        b"trailer\n<< /Root 1 0 R >>\n%%EOF\n"
        + f"\n% {applicant['email']}\n".encode()
    )
    cv.close()

    try:
        driver.get(PUBLIC_APPLY_URL.format(job_id))

        fill(driver, "id_name", applicant["name"])
        fill(driver, "id_email", applicant["email"])
        fill(driver, "id_phone", applicant["phone"])
        fill(driver, "id_address", applicant["address"])
        fill(driver, "id_cover_letter", "Category 10 automated application.")

        wait(driver).until(
            EC.presence_of_element_located((By.ID, "id_cv"))
        ).send_keys(cv.name)

        click(
            driver,
            driver.find_element(
                By.CSS_SELECTOR, "button.submit-application[type='submit']"
            ),
        )

        wait(driver).until(lambda d: not d.find_elements(By.ID, "id_cv"))
    finally:
        os.remove(cv.name)


def _find_application_id(driver, email):
    driver.get(ADMIN_APPLICATIONS_URL)

    row = wait(driver).until(
        EC.presence_of_element_located(
            (By.XPATH, f"//table//tr[contains(., '{email}')]")
        )
    )

    href = row.find_element(By.CSS_SELECTOR, "a.action-view").get_attribute("href")
    return int(re.search(r"/applications/(\d+)/", href).group(1))


def _delete_job(driver, title):
    """
    Cleanup: delete the test job from the admin jobs list.
    The application is removed too (Job -> JobApplication is CASCADE).
    """
    driver.get(ADMIN_JOBS_URL)

    row = wait(driver).until(
        EC.presence_of_element_located(
            (By.XPATH, f"//table//tr[contains(., '{title}')]")
        )
    )

    click(driver, row.find_element(By.CSS_SELECTOR, "button.action-delete"))
    wait(driver, 5).until(EC.alert_is_present()).accept()


@pytest.fixture(scope="module")
def ctx():
    password = os.getenv("ADMIN_TEST_PASSWORD")
    if not password:
        pytest.skip("ADMIN_TEST_PASSWORD environment variable is not set.")

    username = os.getenv("ADMIN_TEST_USERNAME", "sami")

    letters = "".join(c for c in uuid.uuid4().hex if c.isalpha())[:8]

    data = {
        "name": f"Selenium Candidate {letters}",
        "email": f"selenium_{uuid.uuid4().hex[:10]}@example.com",
        "phone": "01712345678",
        "address": f"Dhaka Test Address {letters}",
        "job_title": f"Category10 Job {uuid.uuid4().hex[:6]}",
    }

    browser = _seed_driver()

    try:
        login_admin(browser, username, password)

        data["job_id"] = _create_job(browser, data["job_title"])
        _submit_application(browser, data["job_id"], data)

        data["app_id"] = _find_application_id(browser, data["email"])
        data["detail_url"] = ADMIN_DETAIL_URL.format(data["app_id"])

        browser.get(data["detail_url"])
        data["cv_url"] = wait(browser).until(
            EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "Download CV"))
        ).get_attribute("href")

        yield data

    finally:
        try:
            _delete_job(browser, data["job_title"])
        except Exception:
            pass
        browser.quit()


@pytest.fixture
def admin_session(driver, admin_credentials):
    login_admin(driver, admin_credentials.username, admin_credentials.password)
    return driver


# ============================================================
# 10.1 — APPLICATION LIST
# ============================================================

def test_10_1_application_list(admin_session, ctx):
    admin_session.get(ADMIN_APPLICATIONS_URL)

    row = wait(admin_session).until(
        EC.presence_of_element_located(
            (By.XPATH, f"//table//tr[contains(., '{ctx['email']}')]")
        )
    )

    assert ctx["name"] in row.text
    assert ctx["job_title"] in row.text
    assert f"#{ctx['app_id']}" in row.text


# ============================================================
# 10.2 — APPLICATION DETAILS
# ============================================================

def test_10_2_application_details(admin_session, ctx):
    admin_session.get(ADMIN_APPLICATIONS_URL)

    row = wait(admin_session).until(
        EC.presence_of_element_located(
            (By.XPATH, f"//table//tr[contains(., '{ctx['email']}')]")
        )
    )

    click(admin_session, row.find_element(By.CSS_SELECTOR, "a.action-view"))

    wait(admin_session).until(lambda d: "Personal Information" in body_text(d))

    assert ctx["name"] in body_text(admin_session)
    assert ctx["job_title"] in body_text(admin_session)


# ============================================================
# 10.3 — APPLICANT INFORMATION
# ============================================================

def test_10_3_applicant_information(admin_session, ctx):
    admin_session.get(ctx["detail_url"])
    text = wait(admin_session).until(lambda d: body_text(d))

    for key in ("name", "email", "phone", "address"):
        assert ctx[key] in text, f"Applicant {key} not displayed correctly."

    assert ctx["job_title"] in text


# ============================================================
# 10.4 — CV LINK
# ============================================================

def test_10_4_cv_link(admin_session, ctx):
    admin_session.get(ctx["detail_url"])

    link = wait(admin_session).until(
        EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "Download CV"))
    )

    href = link.get_attribute("href")

    assert href and href.startswith(("http://", "https://"))
    assert urlparse(href).path, f"Unexpected CV URL: {href}"


# ============================================================
# 10.5 — CV DOWNLOAD
# ============================================================

def test_10_5_cv_download(admin_session, ctx):
    admin_session.get(ctx["detail_url"])

    href = wait(admin_session).until(
        EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "Download CV"))
    ).get_attribute("href")

    status, _, content_type, data = http_get(href, admin_session.get_cookies())

    assert status == 200, f"CV download failed with HTTP {status}"
    assert is_pdf(content_type, data), (
        f"Response is not a PDF (Content-Type: {content_type})"
    )


# ============================================================
# 10.6 — ANONYMOUS ACCESS
# ============================================================

def test_10_6_anonymous_access(driver, ctx):
    driver.get(ADMIN_APPLICATIONS_URL)

    assert redirected_to_login(driver), (
        "SECURITY FAILURE: anonymous user was not redirected to login "
        "from the application list."
    )
    assert_no_private_data(driver, ctx)


# ============================================================
# 10.7 — DIRECT DETAIL URL
# ============================================================

def test_10_7_direct_detail_url(driver, ctx):
    driver.get(ctx["detail_url"])

    assert redirected_to_login(driver), (
        "SECURITY FAILURE: anonymous user can open a direct "
        "application detail URL."
    )
    assert_no_private_data(driver, ctx)


# ============================================================
# 10.8 — APPLICATION ID MANIPULATION
# ============================================================

def test_10_8_id_manipulation_anonymous(driver, ctx):
    ids = [ctx["app_id"] - 1, ctx["app_id"] + 1, ctx["app_id"] + 99999, 0]

    for app_id in ids:
        if app_id < 0:
            continue

        driver.get(ADMIN_DETAIL_URL.format(app_id))

        assert redirected_to_login(driver), (
            f"SECURITY FAILURE: anonymous user reached application {app_id}"
        )
        assert_no_private_data(driver, ctx)


def test_10_8_id_manipulation_admin_nonexistent(admin_session, ctx):
    admin_session.get(ADMIN_DETAIL_URL.format(ctx["app_id"] + 99999))

    text = body_text(admin_session).lower()

    assert "not found" in text or "404" in text, (
        "A non-existent application ID should return a 404 page."
    )
    assert ctx["email"] not in admin_session.page_source
    assert "traceback" not in text, (
        "Server error details are exposed for an invalid application ID."
    )


# ============================================================
# 10.9 — STATUS VISIBILITY
# ============================================================

def test_10_9_status_visibility(driver, admin_credentials, ctx):
    # Authorized admin sees the status.
    login_admin(driver, admin_credentials.username, admin_credentials.password)
    driver.get(ctx["detail_url"])

    status_select = wait(driver).until(
        EC.presence_of_element_located((By.ID, "status"))
    )
    assert status_select.get_attribute("value") in ("waiting", "shortlisted", "rejected")

    driver.get(ADMIN_APPLICATIONS_URL)
    row = wait(driver).until(
        EC.presence_of_element_located(
            (By.XPATH, f"//table//tr[contains(., '{ctx['email']}')]")
        )
    )
    assert row.find_element(By.CSS_SELECTOR, ".application-status").text.strip()

    # After logout, status must not be disclosed anywhere.
    logout_admin(driver)

    for url in (
        ctx["detail_url"],
        ADMIN_APPLICATIONS_URL,
        PUBLIC_JOB_DETAIL_URL.format(ctx["job_id"]),
        PUBLIC_JOBS_URL,
    ):
        driver.get(url)

        assert not driver.find_elements(By.CSS_SELECTOR, ".application-status"), (
            f"SECURITY FAILURE: application status visible at {url}"
        )
        assert not driver.find_elements(By.ID, "status"), (
            f"SECURITY FAILURE: status control visible at {url}"
        )
        assert_no_private_data(driver, ctx)


# ============================================================
# 10.10 — LOGOUT PROTECTION
# ============================================================

def test_10_10_logout_protection(admin_session, ctx):
    admin_session.get(ctx["detail_url"])
    assert ctx["email"] in admin_session.page_source

    logout_admin(admin_session)

    admin_session.get(ctx["detail_url"])
    assert redirected_to_login(admin_session), (
        "SECURITY FAILURE: detail page accessible after logout."
    )
    assert_no_private_data(admin_session, ctx)


# ============================================================
# 10.11 — PRIVATE INFORMATION NOT IN PUBLIC PAGES
# ============================================================

def test_10_11_private_information_not_public(driver, ctx):
    public_pages = [
        BASE_URL + "/",
        PUBLIC_JOBS_URL,
        PUBLIC_JOB_DETAIL_URL.format(ctx["job_id"]),
        PUBLIC_APPLY_URL.format(ctx["job_id"]),
        BASE_URL + "/contact/",
        BASE_URL + "/news/",
    ]

    for url in public_pages:
        driver.get(url)
        text = body_text(driver)
        source = driver.page_source

        for key in ("name", "email", "phone", "address"):
            assert ctx[key] not in text and ctx[key] not in source, (
                f"SECURITY FAILURE: applicant {key} exposed at {url}"
            )


# ============================================================
# 10.12 — UNAUTHORIZED FILE ACCESS
# ============================================================

def test_10_12_unauthorized_file_access(ctx):
    """
    Request the exact CV URL with no session cookies.
    It must not return the PDF.
    """
    status, final_url, content_type, data = http_get(ctx["cv_url"])

    leaked = status == 200 and is_pdf(content_type, data)

    assert not leaked, (
        "SECURITY FAILURE: private CV is retrievable without authentication.\n"
        f"URL: {ctx['cv_url']}\nHTTP {status}, Content-Type: {content_type}"
    )


def test_10_12_unauthorized_file_access_in_browser(driver, ctx):
    driver.get(ctx["cv_url"])

    content_type = driver.execute_script("return document.contentType")

    assert content_type != "application/pdf" or redirected_to_login(driver), (
        "SECURITY FAILURE: anonymous browser can open the CV directly."
    )