
import re
import uuid

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
    NoAlertPresentException,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"
WAIT_SECONDS = 15
CAREER_URL = "/jobs/"


# ============================================================
# PAGE NAVIGATION HELPERS
# ============================================================

def current_page_path(driver):
    """Get the current page path, including AJAX navigation."""

    return driver.execute_script(
        """
        return sessionStorage.getItem('anantaCurrentPage')
            || window.location.pathname;
        """
    )


def open_page(driver, path):
    """Open a page and wait for it to load."""

    driver.get(f"{BASE_URL}{path}")

    wait = WebDriverWait(driver, WAIT_SECONDS)

    wait.until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    wait.until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    wait.until(
        lambda d: current_page_path(d) == path
    )


def open_job_detail(driver, job_id):
    """Open a job details page."""

    open_page(driver, f"/jobs/{job_id}/")

    WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".job-detail-hero")
        )
    )


def open_application_form(driver, job_id):
    """Open the application form."""

    path = f"/jobs/{job_id}/apply/"

    open_page(driver, path)

    WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "form.application-form")
        )
    )


# ============================================================
# CLICK DIAGNOSTIC HELPER
# ============================================================

def get_element_at_center(driver, element):
    """
    Find the element covering the center of the target.

    Scroll first because elementFromPoint() only works
    with coordinates inside the visible browser viewport.
    """

    return driver.execute_script(
        """
        const target = arguments[0];

        target.scrollIntoView({
            behavior: 'instant',
            block: 'center',
            inline: 'center'
        });

        const rect = target.getBoundingClientRect();

        const x = rect.left + rect.width / 2;
        const y = rect.top + rect.height / 2;

        if (
            x < 0 ||
            y < 0 ||
            x >= window.innerWidth ||
            y >= window.innerHeight
        ) {
            return "Target center is outside viewport";
        }

        const found = document.elementFromPoint(x, y);

        if (!found) {
            return "No element found";
        }

        return {
            tag: found.tagName,
            id: found.id,
            className: String(found.className),
            text: (found.innerText || "").slice(0, 100)
        };
        """,
        element
    )


# ============================================================
# SAFE CLICK HELPER
# ============================================================

def safe_click(driver, element):
    """
    Try a normal click, then ActionChains, then JavaScript.

    JavaScript is only a final fallback. It does not prove
    that a real user can physically click through an overlay.
    """

    wait = WebDriverWait(driver, WAIT_SECONDS)

    driver.execute_script(
        """
        arguments[0].scrollIntoView({
            behavior: 'instant',
            block: 'center',
            inline: 'center'
        });
        """,
        element
    )

    wait.until(
        lambda d: element.is_displayed() and element.is_enabled()
    )

    try:
        element.click()
        return

    except ElementClickInterceptedException:

        print("\nNormal Selenium click was intercepted.")

        print(
            "Element at target center:",
            get_element_at_center(driver, element)
        )

    except StaleElementReferenceException:
        raise

    try:
        ActionChains(driver) \
            .move_to_element(element) \
            .pause(0.3) \
            .click() \
            .perform()

        return

    except ElementClickInterceptedException:

        print("ActionChains click was also intercepted.")

        print(
            "Element at target center:",
            get_element_at_center(driver, element)
        )

    print("Using JavaScript click as final fallback.")

    driver.execute_script(
        "arguments[0].click();",
        element
    )


# ============================================================
# JOB LISTING HELPERS
# ============================================================

def page_text(driver):
    """Return visible page text in lowercase."""

    return driver.find_element(
        By.TAG_NAME,
        "body"
    ).text.lower()


def get_job_ids_from_listing(driver):
    """Extract published job IDs from the listing page."""

    open_page(driver, CAREER_URL)

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: (
            d.find_elements(
                By.CSS_SELECTOR,
                "article.job-card"
            )
            or d.find_elements(
                By.CSS_SELECTOR,
                ".no-jobs"
            )
        )
    )

    job_ids = []

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        "article.job-card"
    )

    for card in cards:

        links = card.find_elements(
            By.CSS_SELECTOR,
            "a.job-button"
        )

        if not links:
            continue

        href = links[0].get_attribute("href") or ""

        match = re.search(
            r"/jobs/(\d+)/",
            href
        )

        if match:
            job_ids.append(int(match.group(1)))

    return job_ids


def get_job_id_from_listing(driver):
    """Return the first published job ID."""

    job_ids = get_job_ids_from_listing(driver)

    if not job_ids:
        pytest.skip(
            "No published job vacancies are available."
        )

    return job_ids[0]


def get_form_field(driver, field_name):
    """Find a form field using its name attribute."""

    return WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located(
            (By.NAME, field_name)
        )
    )


# ============================================================
# APPLICATION FORM HELPERS
# ============================================================

def unique_email():
    """Generate a unique email for each test."""

    return f"selenium_{uuid.uuid4().hex[:12]}@example.com"


def create_valid_pdf(tmp_path):
    """Create a small PDF test file."""

    pdf_path = tmp_path / "selenium_test_cv.pdf"

    pdf_content = (
        b"%PDF-1.4\n"
        b"1 0 obj\n"
        b"<< /Type /Catalog >>\n"
        b"endobj\n"
        b"%%EOF"
    )

    pdf_path.write_bytes(pdf_content)

    return str(pdf_path)


def create_invalid_file(tmp_path):
    """Create a TXT file for invalid file type testing."""

    file_path = tmp_path / "invalid_cv.txt"

    file_path.write_text(
        "This is not a valid CV document.",
        encoding="utf-8"
    )

    return str(file_path)


def create_oversized_pdf(tmp_path):
    """Create a PDF larger than the 5 MB upload limit."""

    file_path = tmp_path / "oversized_cv.pdf"

    file_path.write_bytes(
        b"%PDF-1.4\n" + (
            b"A" * (5 * 1024 * 1024 + 100)
        )
    )

    return str(file_path)


def fill_valid_application(driver, email, cv_path):
    """Fill the application form with valid information."""

    get_form_field(driver, "name").send_keys(
        "Selenium Test Applicant"
    )

    get_form_field(driver, "email").send_keys(email)

    get_form_field(driver, "phone").send_keys(
        "01712345678"
    )

    get_form_field(driver, "address").send_keys(
        "Dhaka, Bangladesh"
    )

    get_form_field(driver, "cover_letter").send_keys(
        "I am interested in applying for this position."
    )

    get_form_field(driver, "cv").send_keys(cv_path)


def submit_form(driver, bypass_browser_validation=False):
    """
    Submit the application form.

    Set bypass_browser_validation=True to test Django's
    server-side validation instead of browser validation.
    """

    wait = WebDriverWait(driver, WAIT_SECONDS)

    form = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "form.application-form")
        )
    )

    if bypass_browser_validation:
        driver.execute_script(
            "arguments[0].noValidate = true;",
            form
        )

    button = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "button.submit-application")
        )
    )

    wait.until(
        lambda d: button.is_displayed() and button.is_enabled()
    )

    print(
        "\nSubmit button diagnostic:",
        get_element_at_center(driver, button)
    )

    safe_click(driver, button)


# ============================================================
# VALIDATION ERROR HELPERS
# ============================================================

def get_validation_errors(driver):
    """
    Collect Django and custom validation error messages.

    Re-finds elements from the current DOM and handles stale
    references caused by form re-rendering.
    """

    selectors = [
        ".errorlist",
        ".field-error",
        ".form-errors",
        ".error-message",
        ".invalid-feedback",
        "[role='alert']",
        "[aria-live='assertive']",
        "[class*='error']",
    ]

    messages = []

    for selector in selectors:

        try:
            elements = driver.find_elements(
                By.CSS_SELECTOR,
                selector
            )

            for element in elements:

                try:
                    if not element.is_displayed():
                        continue

                    message = element.text.strip()

                    if message and message not in messages:
                        messages.append(message)

                except StaleElementReferenceException:
                    continue

        except StaleElementReferenceException:
            continue

    return " ".join(messages).lower()


def wait_for_validation_errors(driver):
    """
    Wait until validation messages appear.

    The helper searches the current DOM on each attempt.
    """

    WebDriverWait(
        driver,
        WAIT_SECONDS
    ).until(
        lambda d: bool(get_validation_errors(d))
    )

    return get_validation_errors(driver)


def wait_for_job_detail(driver, job_id):
    """Wait until the application redirects to job details."""

    expected_path = f"/jobs/{job_id}/"

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: current_page_path(d) == expected_path
    )

    WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".job-detail-hero")
        )
    )


# ============================================================
# DATABASE HELPERS
# ============================================================

def application_count(django_db_blocker, email, job_id=None):
    """
    Count applications in the configured Django database.

    The test process and running server must use the same
    database configuration for this result to match.
    """

    from Ananta_app.models import JobApplication

    with django_db_blocker.unblock():

        queryset = JobApplication.objects.filter(
            email__iexact=email
        )

        if job_id is not None:
            queryset = queryset.filter(
                job_id=job_id
            )

        return queryset.count()


# ============================================================
# TEST DATA FIXTURE AND CLEANUP
# ============================================================

@pytest.fixture
def applicant_data(tmp_path, django_db_blocker):
    """Create unique test applicant data and clean up afterward."""

    data = {
        "email": unique_email(),
        "cv_path": create_valid_pdf(tmp_path),
    }

    yield data

    from Ananta_app.models import JobApplication

    with django_db_blocker.unblock():

        applications = JobApplication.objects.filter(
            email__iexact=data["email"]
        )

        for application in applications:

            if application.cv:
                application.cv.delete(save=False)

            application.delete()


# ============================================================
# CATEGORY 6 — CAREER AND JOB VACANCY TESTING
# ============================================================


# ------------------------------------------------------------
# 6.1 Career page loading
# ------------------------------------------------------------

def test_6_1_career_page_loading(driver):

    open_page(driver, CAREER_URL)

    assert current_page_path(driver) == CAREER_URL

    assert driver.find_element(
        By.CSS_SELECTOR,
        ".jobs-hero"
    ).is_displayed()

    assert "join our team" in page_text(driver)


# ------------------------------------------------------------
# 6.2 Job listing
# ------------------------------------------------------------

def test_6_2_job_listing(driver):

    open_page(driver, CAREER_URL)

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        "article.job-card"
    )

    if cards:

        assert len(cards) > 0

        for card in cards:
            assert card.is_displayed()

    else:

        assert driver.find_element(
            By.CSS_SELECTOR,
            ".no-jobs"
        ).is_displayed()


# ------------------------------------------------------------
# 6.3 Job title
# ------------------------------------------------------------

def test_6_3_job_title(driver):

    open_page(driver, CAREER_URL)

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        "article.job-card"
    )

    if not cards:
        pytest.skip("No job cards are available.")

    for card in cards:

        title = card.find_element(
            By.CSS_SELECTOR,
            "h3"
        )

        assert title.is_displayed()
        assert title.text.strip() != ""


# ------------------------------------------------------------
# 6.4 Job details
# ------------------------------------------------------------

def test_6_4_job_details(driver):

    job_id = get_job_id_from_listing(driver)

    open_job_detail(driver, job_id)

    body = page_text(driver)

    assert driver.find_element(
        By.CSS_SELECTOR,
        ".job-detail-hero"
    ).is_displayed()

    assert "apply" in body
    assert len(body.strip()) > 0


# ------------------------------------------------------------
# 6.5 Apply button
# ------------------------------------------------------------

def test_6_5_apply_button(driver):

    job_id = get_job_id_from_listing(driver)

    open_job_detail(driver, job_id)

    apply_button = WebDriverWait(
        driver,
        WAIT_SECONDS
    ).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "a.apply-button")
        )
    )

    assert apply_button.is_displayed()

    href = apply_button.get_attribute("href") or ""

    assert f"/jobs/{job_id}/apply/" in href

    safe_click(driver, apply_button)

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: current_page_path(d)
        == f"/jobs/{job_id}/apply/"
    )

    assert driver.find_element(
        By.CSS_SELECTOR,
        "form.application-form"
    ).is_displayed()


# ------------------------------------------------------------
# 6.6 Application form
# ------------------------------------------------------------

def test_6_6_application_form(driver):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    form = driver.find_element(
        By.CSS_SELECTOR,
        "form.application-form"
    )

    assert form.is_displayed()

    assert get_form_field(driver, "name").is_displayed()
    assert get_form_field(driver, "email").is_displayed()
    assert get_form_field(driver, "phone").is_displayed()
    assert get_form_field(driver, "cv").is_displayed()


# ------------------------------------------------------------
# 6.7 Name field
# ------------------------------------------------------------

def test_6_7_name_field(driver):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    name_field = get_form_field(driver, "name")

    name_field.send_keys("Selenium Test Applicant")

    assert name_field.get_attribute("value") == (
        "Selenium Test Applicant"
    )


# ------------------------------------------------------------
# 6.8 Email field
# ------------------------------------------------------------

def test_6_8_email_field(driver):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    email = unique_email()

    email_field = get_form_field(driver, "email")

    email_field.send_keys(email)

    assert email_field.get_attribute("value") == email


# ------------------------------------------------------------
# 6.9 Phone field
# ------------------------------------------------------------

def test_6_9_phone_field(driver):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    phone_field = get_form_field(driver, "phone")

    phone_field.send_keys("01712345678")

    assert phone_field.get_attribute("value") == (
        "01712345678"
    )


# ------------------------------------------------------------
# 6.10 Required fields
# ------------------------------------------------------------

def test_6_10_required_fields(driver):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    required_fields = [
        "name",
        "email",
        "phone",
        "cv",
    ]

    for field_name in required_fields:

        field = get_form_field(driver, field_name)

        assert field.get_attribute("required") is not None, (
            f"{field_name} should be a required field."
        )


# ------------------------------------------------------------
# 6.11 Empty submission
# ------------------------------------------------------------

def test_6_11_empty_submission(driver):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    form = driver.find_element(
        By.CSS_SELECTOR,
        "form.application-form"
    )

    is_valid = driver.execute_script(
        "return arguments[0].checkValidity();",
        form
    )

    assert is_valid is False


# ------------------------------------------------------------
# 6.12 Invalid email
# ------------------------------------------------------------

def test_6_12_invalid_email(driver, tmp_path):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    get_form_field(driver, "name").send_keys(
        "Selenium Test Applicant"
    )

    get_form_field(driver, "email").send_keys(
        "invalid-email"
    )

    get_form_field(driver, "phone").send_keys(
        "01712345678"
    )

    cv_path = create_valid_pdf(tmp_path)

    get_form_field(driver, "cv").send_keys(cv_path)

    submit_form(
        driver,
        bypass_browser_validation=True
    )

    assert current_page_path(driver) == (
        f"/jobs/{job_id}/apply/"
    )

    errors = wait_for_validation_errors(driver)

    assert errors, "Expected an email validation error."


# ------------------------------------------------------------
# 6.13 Invalid phone
# ------------------------------------------------------------

def test_6_13_invalid_phone(driver, tmp_path):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    get_form_field(driver, "name").send_keys(
        "Selenium Test Applicant"
    )

    get_form_field(driver, "email").send_keys(
        unique_email()
    )

    get_form_field(driver, "phone").send_keys(
        "ABC123"
    )

    cv_path = create_valid_pdf(tmp_path)

    get_form_field(driver, "cv").send_keys(cv_path)

    submit_form(
        driver,
        bypass_browser_validation=True
    )

    assert current_page_path(driver) == (
        f"/jobs/{job_id}/apply/"
    )

    errors = wait_for_validation_errors(driver)

    assert errors, "Expected a phone validation error."


# ------------------------------------------------------------
# 6.14 Long input
# ------------------------------------------------------------

def test_6_14_long_input(driver, tmp_path):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    name_field = get_form_field(driver, "name")

    long_name = "A" * 151

    driver.execute_script(
        "arguments[0].removeAttribute('maxlength');",
        name_field
    )

    name_field.send_keys(long_name)

    get_form_field(driver, "email").send_keys(
        unique_email()
    )

    get_form_field(driver, "phone").send_keys(
        "01712345678"
    )

    cv_path = create_valid_pdf(tmp_path)

    get_form_field(driver, "cv").send_keys(cv_path)

    submit_form(
        driver,
        bypass_browser_validation=True
    )

    assert current_page_path(driver) == (
        f"/jobs/{job_id}/apply/"
    )

    assert wait_for_validation_errors(driver), (
        "Expected a validation error for the long name."
    )


# ------------------------------------------------------------
# 6.15 Special characters
# ------------------------------------------------------------

def test_6_15_special_characters(driver, tmp_path):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    payload = "<script>alert(1)</script>"

    get_form_field(driver, "name").send_keys(payload)

    get_form_field(driver, "email").send_keys(
        unique_email()
    )

    get_form_field(driver, "phone").send_keys(
        "01712345678"
    )

    cv_path = create_valid_pdf(tmp_path)

    get_form_field(driver, "cv").send_keys(cv_path)

    submit_form(
        driver,
        bypass_browser_validation=True
    )

    assert current_page_path(driver) == (
        f"/jobs/{job_id}/apply/"
    )

    errors = wait_for_validation_errors(driver)

    assert errors, (
        "Expected invalid name characters to be rejected."
    )

    injected_script_count = driver.execute_script(
        """
        return Array.from(document.scripts).filter(
            script => script.textContent.includes(
                'alert(1)'
            )
        ).length;
        """
    )

    assert injected_script_count == 0

    with pytest.raises(NoAlertPresentException):
        driver.switch_to.alert


# ------------------------------------------------------------
# 6.16 CV upload
# ------------------------------------------------------------

def test_6_16_cv_upload(driver, tmp_path):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    cv_path = create_valid_pdf(tmp_path)

    cv_field = get_form_field(driver, "cv")

    cv_field.send_keys(cv_path)

    uploaded_value = cv_field.get_attribute("value")

    assert "selenium_test_cv.pdf" in uploaded_value.lower()


# ------------------------------------------------------------
# 6.17 Invalid file type
# ------------------------------------------------------------

def test_6_17_invalid_file_type(driver, tmp_path):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    get_form_field(driver, "name").send_keys(
        "Selenium Test Applicant"
    )

    get_form_field(driver, "email").send_keys(
        unique_email()
    )

    get_form_field(driver, "phone").send_keys(
        "01712345678"
    )

    invalid_file = create_invalid_file(tmp_path)

    get_form_field(driver, "cv").send_keys(invalid_file)

    submit_form(
        driver,
        bypass_browser_validation=True
    )

    assert current_page_path(driver) == (
        f"/jobs/{job_id}/apply/"
    )

    errors = wait_for_validation_errors(driver)

    assert errors, "Expected an invalid CV file type error."


# ------------------------------------------------------------
# 6.18 File size
# ------------------------------------------------------------

def test_6_18_file_size(driver, tmp_path):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    get_form_field(driver, "name").send_keys(
        "Selenium Test Applicant"
    )

    get_form_field(driver, "email").send_keys(
        unique_email()
    )

    get_form_field(driver, "phone").send_keys(
        "01712345678"
    )

    oversized_file = create_oversized_pdf(tmp_path)

    get_form_field(driver, "cv").send_keys(
        oversized_file
    )

    submit_form(
        driver,
        bypass_browser_validation=True
    )

    assert current_page_path(driver) == (
        f"/jobs/{job_id}/apply/"
    )

    errors = wait_for_validation_errors(driver)

    assert errors, "Expected an oversized CV validation error."


# ------------------------------------------------------------
# 6.19 Successful submission
# ------------------------------------------------------------

def test_6_19_successful_submission(
    driver,
    applicant_data
):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, job_id)

    assert current_page_path(driver) == (
        f"/jobs/{job_id}/"
    )


# ------------------------------------------------------------
# 6.20 Confirmation message
# ------------------------------------------------------------

def test_6_20_confirmation_message(
    driver,
    applicant_data
):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, job_id)

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: "submitted successfully" in page_text(d)
    )

    assert "submitted successfully" in page_text(driver)


# ------------------------------------------------------------
# 6.21 Database persistence
# ------------------------------------------------------------

def test_6_21_database_persistence(
    driver,
    applicant_data,
    django_db_blocker
):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, job_id)

    count = application_count(
        django_db_blocker,
        applicant_data["email"],
        job_id
    )

    assert count == 1


# ------------------------------------------------------------
# 6.22 Double-click submission
# ------------------------------------------------------------

def test_6_22_double_click_submission(
    driver,
    applicant_data,
    django_db_blocker
):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    button = driver.find_element(
        By.CSS_SELECTOR,
        "button.submit-application"
    )

    driver.execute_script(
        """
        arguments[0].scrollIntoView({
            behavior: 'instant',
            block: 'center'
        });
        """,
        button
    )

    ActionChains(driver) \
        .move_to_element(button) \
        .double_click() \
        .perform()

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: (
            current_page_path(d) == f"/jobs/{job_id}/"
            or "already applied" in page_text(d)
        )
    )

    count = application_count(
        django_db_blocker,
        applicant_data["email"],
        job_id
    )

    assert count == 1, (
        f"Expected one application after double-click, "
        f"but found {count}."
    )


# ------------------------------------------------------------
# 6.23 Duplicate application
# ------------------------------------------------------------

def test_6_23_duplicate_application(
    driver,
    applicant_data,
    django_db_blocker
):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, job_id)

    open_application_form(driver, job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, job_id)

    body = page_text(driver)

    assert "already applied" in body

    count = application_count(
        django_db_blocker,
        applicant_data["email"],
        job_id
    )

    assert count == 1


# ------------------------------------------------------------
# 6.24 Different job application
# ------------------------------------------------------------

def test_6_24_different_job_application(
    driver,
    applicant_data,
    django_db_blocker
):

    job_ids = get_job_ids_from_listing(driver)

    if len(job_ids) < 2:
        pytest.skip(
            "At least two published jobs are required."
        )

    first_job_id = job_ids[0]
    second_job_id = job_ids[1]

    open_application_form(driver, first_job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, first_job_id)

    open_application_form(driver, second_job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, second_job_id)

    first_count = application_count(
        django_db_blocker,
        applicant_data["email"],
        first_job_id
    )

    second_count = application_count(
        django_db_blocker,
        applicant_data["email"],
        second_job_id
    )

    assert first_count == 1
    assert second_count == 1


# ------------------------------------------------------------
# 6.25 Refresh after submission
# ------------------------------------------------------------

def test_6_25_refresh_after_submission(
    driver,
    applicant_data,
    django_db_blocker
):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, job_id)

    driver.refresh()

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: current_page_path(d)
        == f"/jobs/{job_id}/"
    )

    count = application_count(
        django_db_blocker,
        applicant_data["email"],
        job_id
    )

    assert count == 1


# ------------------------------------------------------------
# 6.26 Back-button behavior
# ------------------------------------------------------------

def test_6_26_back_button_behavior(
    driver,
    applicant_data,
    django_db_blocker
):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    fill_valid_application(
        driver,
        applicant_data["email"],
        applicant_data["cv_path"]
    )

    submit_form(driver)

    wait_for_job_detail(driver, job_id)

    driver.back()

    WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    count = application_count(
        django_db_blocker,
        applicant_data["email"],
        job_id
    )

    assert count == 1


# ------------------------------------------------------------
# 6.27 Submission error
# ------------------------------------------------------------

def test_6_27_submission_error(driver):

    job_id = get_job_id_from_listing(driver)

    open_application_form(driver, job_id)

    get_form_field(driver, "name").send_keys(
        "Selenium Test Applicant"
    )

    get_form_field(driver, "email").send_keys(
        unique_email()
    )

    get_form_field(driver, "phone").send_keys(
        "01712345678"
    )

    # Intentionally do not upload a CV.
    submit_form(
        driver,
        bypass_browser_validation=True
    )

    assert current_page_path(driver) == (
        f"/jobs/{job_id}/apply/"
    )

    errors = wait_for_validation_errors(driver)

    assert errors, (
        "Expected Django to display a validation error "
        "when the required CV is missing."
    )
