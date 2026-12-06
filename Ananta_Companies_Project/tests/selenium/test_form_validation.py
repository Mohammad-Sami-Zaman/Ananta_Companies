
import os
import re
import uuid
from urllib.parse import urlparse

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = os.getenv(
    "BASE_URL",
    "http://192.168.18.103:8000"
).rstrip("/")

JOBS_URL = f"{BASE_URL}/jobs/"

WAIT_TIME = 20


# ============================================================
# GENERAL HELPERS
# ============================================================

def wait_for_page(driver):
    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )


def wait_for_new_document(driver, old_time_origin):
    """
    Waits until the browser loads a new document.

    Avoids relying on Selenium staleness_of() when Chrome
    replaces the original document.
    """

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return performance.timeOrigin;"
        ) != old_time_origin
    )

    wait_for_page(driver)


def body_text(driver):
    return driver.find_element(
        By.TAG_NAME,
        "body"
    ).text


def unique_email():
    return (
        f"selenium_{uuid.uuid4().hex[:12]}"
        "@example.com"
    )


def logical_page_path(driver):
    """
    Gets the actual Django page path.

    AJAX navigation keeps the visible browser URL at '/'.
    The actual path is stored in history.state and sessionStorage.
    """

    path = driver.execute_script("""
        const statePath =
            window.history.state &&
            window.history.state.url;

        const storedPath =
            sessionStorage.getItem("anantaCurrentPage");

        return (
            statePath ||
            storedPath ||
            window.location.pathname
        );
    """)

    parsed = urlparse(path)

    return parsed.path + (
        f"?{parsed.query}" if parsed.query else ""
    )


def find_field(driver, field_name):
    """
    Finds Django-generated fields.

    name         -> id_name
    email        -> id_email
    phone        -> id_phone
    address      -> id_address
    cover_letter -> id_cover_letter
    cv           -> id_cv
    """

    return driver.find_element(
        By.ID,
        f"id_{field_name}"
    )


def field_error(driver, field_name):
    """
    Finds visible validation errors close to the relevant field.

    Does not depend on one specific template wrapper class.
    """

    fields = driver.find_elements(
        By.ID,
        f"id_{field_name}"
    )

    if not fields:
        return []

    field = fields[0]

    error_container = driver.execute_script("""
        const field = arguments[0];

        const knownWrappers = [
            ".form-group",
            ".field-wrapper",
            ".form-field",
            ".mb-3"
        ];

        for (const selector of knownWrappers) {
            const wrapper = field.closest(selector);

            if (wrapper) {
                const errors = wrapper.querySelectorAll(
                    ".field-error"
                );

                if (errors.length) {
                    return wrapper;
                }
            }
        }

        let parent = field.parentElement;

        while (parent && parent.tagName !== "FORM") {
            const errors = parent.querySelectorAll(
                ".field-error"
            );

            if (errors.length) {
                return parent;
            }

            parent = parent.parentElement;
        }

        return null;
    """, field)

    if error_container is None:
        return []

    messages = error_container.find_elements(
        By.CSS_SELECTOR,
        ".field-error"
    )

    return [
        message.text.strip()
        for message in messages
        if message.is_displayed() and message.text.strip()
    ]


def collect_application_errors(driver):
    errors = {}

    for field_name in [
        "name",
        "email",
        "phone",
        "address",
        "cover_letter",
        "cv"
    ]:

        messages = field_error(
            driver,
            field_name
        )

        if messages:
            errors[field_name] = messages

    for element in driver.find_elements(
        By.CSS_SELECTOR,
        ".form-errors"
    ):

        if element.is_displayed() and element.text.strip():
            errors["form"] = element.text.strip()

    return errors


def assert_application_form_visible(driver):
    forms = driver.find_elements(
        By.CSS_SELECTOR,
        "form.application-form"
    )

    assert forms, (
        "Application form is not displayed.\n"
        f"Browser URL: {driver.current_url}\n"
        f"Logical URL: {logical_page_path(driver)}\n"
        f"Page title: {driver.title}\n"
        f"Page text: {body_text(driver)[:1500]}"
    )


def assert_application_path(driver):
    path = urlparse(
        logical_page_path(driver)
    ).path

    assert re.fullmatch(
        r"/jobs/\d+/apply/?",
        path
    ), (
        "The application form is not on its expected Django URL.\n"
        f"Logical URL: {logical_page_path(driver)}"
    )


def assert_job_detail_path(driver):
    path = urlparse(
        logical_page_path(driver)
    ).path

    assert re.fullmatch(
        r"/jobs/\d+/?",
        path
    ), (
        "The application did not redirect to the job detail page.\n"
        f"Logical URL: {logical_page_path(driver)}\n"
        f"Browser URL: {driver.current_url}\n"
        f"Page text: {body_text(driver)[:1500]}"
    )


# ============================================================
# FORM SUBMISSION HELPERS
# ============================================================

def submit_and_wait(driver):
    """
    Submits invalid data to Django.

    form.submit() bypasses the browser submit event listener.

    The form action is explicitly set to the actual Django URL.

    Uses performance.timeOrigin to detect a new document
    instead of EC.staleness_of(form).
    """

    form = driver.find_element(
        By.CSS_SELECTOR,
        "form.application-form"
    )

    actual_path = logical_page_path(driver)

    old_time_origin = driver.execute_script(
        "return performance.timeOrigin;"
    )

    driver.execute_script("""
        const form = arguments[0];
        const path = arguments[1];

        form.action = new URL(
            path,
            window.location.origin
        ).href;

        form.submit();
    """, form, actual_path)

    try:
        wait_for_new_document(
            driver,
            old_time_origin
        )

    except TimeoutException as exc:
        raise AssertionError(
            "The form did not return a new server response.\n"
            f"Submission URL: {actual_path}\n"
            f"Browser URL: {driver.current_url}\n"
            f"Page text: {body_text(driver)[:1500]}"
        ) from exc


def submit_using_button(driver):
    """
    Submits through the actual HTML submit button.

    Used for successful applications and duplicate tests.

    Uses normal browser form submission and waits for a new document.
    """

    form = driver.find_element(
        By.CSS_SELECTOR,
        "form.application-form"
    )

    actual_path = logical_page_path(driver)

    old_time_origin = driver.execute_script(
        "return performance.timeOrigin;"
    )

    submit_button = form.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    )

    driver.execute_script("""
        arguments[0].action = new URL(
            arguments[1],
            window.location.origin
        ).href;
    """, form, actual_path)

    driver.execute_script("""
        arguments[0].scrollIntoView({
            behavior: "instant",
            block: "center"
        });
    """, submit_button)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.element_to_be_clickable(
            (
                By.CSS_SELECTOR,
                "form.application-form button[type='submit']"
            )
        )
    )

    try:
        submit_button.click()

    except ElementClickInterceptedException:
        driver.execute_script(
            "arguments[0].click();",
            submit_button
        )

    try:
        wait_for_new_document(
            driver,
            old_time_origin
        )

    except TimeoutException as exc:
        raise AssertionError(
            "The application form was not submitted.\n"
            "Possible reasons: browser validation failure, "
            "JavaScript issue, or server problem.\n"
            f"Logical URL: {logical_page_path(driver)}\n"
            f"Validation errors: {collect_application_errors(driver)}\n"
            f"Page text: {body_text(driver)[:1500]}"
        ) from exc


def assert_server_validation_response(driver):
    """
    Invalid input should return the application form
    at the original logical Django URL.
    """

    wait_for_page(driver)

    assert_application_form_visible(driver)

    assert_application_path(driver)


def assert_successful_redirect(driver, original_url=None):
    """
    Successful application should redirect to the job detail page.

    Does not compare browser URLs because AJAX keeps the
    browser address bar at '/'.
    """

    assert not driver.find_elements(
        By.CSS_SELECTOR,
        "form.application-form"
    ), (
        "The application form is still displayed."
    )

    assert_job_detail_path(driver)


# ============================================================
# JOB DISCOVERY
# ============================================================

@pytest.fixture
def job_apply_url(driver):

    configured_job_id = os.getenv(
        "SELENIUM_TEST_JOB_ID"
    )

    if configured_job_id:

        if not configured_job_id.isdigit():
            pytest.fail(
                "SELENIUM_TEST_JOB_ID must be numeric."
            )

        return (
            f"{BASE_URL}/jobs/"
            f"{configured_job_id}/apply/"
        )

    driver.get(JOBS_URL)

    wait_for_page(driver)

    job_ids = []

    for link in driver.find_elements(
        By.CSS_SELECTOR,
        "a[href]"
    ):

        href = link.get_attribute("href") or ""

        path = urlparse(href).path

        match = re.fullmatch(
            r"/jobs/(\d+)/?",
            path
        )

        if match:
            job_ids.append(match.group(1))

    if not job_ids:
        pytest.skip(
            "No published job was found. "
            "Publish a job or set SELENIUM_TEST_JOB_ID."
        )

    return (
        f"{BASE_URL}/jobs/"
        f"{job_ids[0]}/apply/"
    )


@pytest.fixture
def open_application_form(
    driver,
    job_apply_url
):

    driver.get(job_apply_url)

    wait_for_page(driver)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (
                By.CSS_SELECTOR,
                "form.application-form"
            )
        )
    )

    assert_application_path(driver)

    return job_apply_url


# ============================================================
# TEST DATA HELPERS
# ============================================================

def create_valid_pdf(tmp_path):

    pdf_path = tmp_path / "selenium_test_cv.pdf"

    pdf_path.write_bytes(
        b"%PDF-1.4\n"
        b"% Selenium CV test document\n"
        b"1 0 obj\n"
        b"<< /Type /Catalog >>\n"
        b"endobj\n"
        b"%%EOF\n"
    )

    return str(pdf_path)


def fill_valid_application(
    driver,
    tmp_path,
    email=None,
    name="Mohammad Sami Zaman",
    phone="01712345678"
):

    if email is None:
        email = unique_email()

    find_field(driver, "name").clear()

    find_field(driver, "name").send_keys(
        name
    )

    find_field(driver, "email").clear()

    find_field(driver, "email").send_keys(
        email
    )

    find_field(driver, "phone").clear()

    find_field(driver, "phone").send_keys(
        phone
    )

    find_field(driver, "address").clear()

    find_field(driver, "address").send_keys(
        "House 10, Road 5, Dhaka"
    )

    find_field(driver, "cover_letter").clear()

    find_field(driver, "cover_letter").send_keys(
        "I am interested in this position. "
        "I have relevant skills and experience."
    )

    find_field(driver, "cv").send_keys(
        create_valid_pdf(tmp_path)
    )

    return email


# ============================================================
# CATEGORY 11 — FORM VALIDATION AND USER INPUT TESTING
# ============================================================


# ------------------------------------------------------------
# 11.1 — Empty form submission
# ------------------------------------------------------------

def test_11_1_empty_application_form(
    driver,
    open_application_form
):

    form = driver.find_element(
        By.CSS_SELECTOR,
        "form.application-form"
    )

    is_valid = driver.execute_script(
        "return arguments[0].checkValidity();",
        form
    )

    assert is_valid is False, (
        "The empty form passed browser validation."
    )

    invalid_fields = driver.find_elements(
        By.CSS_SELECTOR,
        "form.application-form :invalid"
    )

    assert invalid_fields, (
        "No invalid required fields were detected."
    )

    invalid_ids = [
        field.get_attribute("id")
        for field in invalid_fields
    ]

    expected_fields = [
        "id_name",
        "id_email",
        "id_phone",
        "id_cv"
    ]

    assert any(
        field_id in invalid_ids
        for field_id in expected_fields
    ), (
        f"Expected required fields were not invalid. "
        f"Found: {invalid_ids}"
    )


# ------------------------------------------------------------
# 11.2 — Valid application submission
# ------------------------------------------------------------

def test_11_2_valid_application_submission(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path
    )

    submit_using_button(driver)

    assert_successful_redirect(driver)


# ------------------------------------------------------------
# 11.3 — Invalid email address
# ------------------------------------------------------------

def test_11_3_invalid_email(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path,
        email="invalid-email-address"
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "email"
    )

    assert errors, (
        "Django accepted an invalid email address.\n"
        f"Page text: {body_text(driver)[:1000]}"
    )


# ------------------------------------------------------------
# 11.4 — Invalid Bangladesh phone numbers
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "invalid_phone",
    [
        "abcdefg",
        "12345",
        "1234567890123456",
        "01712ABC789",
        "123-456-789",
        "0171234567",
        "017123456789",
        "+880171234567",
        "+88017123456789",
        "+881712345678",
        "8801712345678",
        "01712 345678",
    ]
)
def test_11_4_invalid_phone_numbers(
    driver,
    open_application_form,
    tmp_path,
    invalid_phone
):

    fill_valid_application(
        driver,
        tmp_path
    )

    phone_field = find_field(
        driver,
        "phone"
    )

    phone_field.clear()

    phone_field.send_keys(
        invalid_phone
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "phone"
    )

    assert errors, (
        f"Invalid phone number was accepted: {invalid_phone}\n"
        f"Page text: {body_text(driver)[:1000]}"
    )


# ------------------------------------------------------------
# 11.4.1 — Valid Bangladesh phone numbers
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "valid_phone",
    [
        "01712345678",
        "+8801712345678",
    ]
)
def test_11_4_valid_bangladesh_phone_numbers(
    driver,
    open_application_form,
    tmp_path,
    valid_phone
):

    fill_valid_application(
        driver,
        tmp_path,
        phone=valid_phone
    )

    submit_using_button(driver)

    assert_successful_redirect(driver)


# ------------------------------------------------------------
# 11.5 — Maximum name length
# ------------------------------------------------------------

def test_11_5_name_maximum_length(
    driver,
    open_application_form,
    tmp_path
):
    """
    Tests the 150-character boundary.

    Uses varied synthetic name-like data to avoid triggering
    unrelated anti-spam validation rules.

    This isolates the maximum-length validation.
    """

    name_pattern = (
        "MohammadSamiZamanAbdulKarimNurulIslam"
    )

    valid_150_character_name = (
        name_pattern * 5
    )[:150]

    assert len(valid_150_character_name) == 150

    fill_valid_application(
        driver,
        tmp_path,
        name=valid_150_character_name
    )

    submit_using_button(driver)

    assert_successful_redirect(driver)


def test_11_5_name_exceeds_maximum_length(
    driver,
    open_application_form,
    tmp_path
):
    """
    Tests a 151-character name.

    Removes the HTML maxlength restriction so the value
    reaches Django's server-side validation.
    """

    invalid_151_character_name = ("Ab" * 75) + "A"

    assert len(invalid_151_character_name) == 151

    fill_valid_application(
        driver,
        tmp_path,
        name=invalid_151_character_name
    )

    name_field = find_field(driver, "name")

    driver.execute_script(
        "arguments[0].removeAttribute('maxlength');",
        name_field
    )

    driver.execute_script(
        """
        arguments[0].value = arguments[1];
        arguments[0].dispatchEvent(
            new Event('input', {bubbles: true})
        );
        """,
        name_field,
        invalid_151_character_name
    )

    name_value = name_field.get_attribute("value")

    assert len(name_value) == 151, (
        f"Expected 151 characters, got {len(name_value)}"
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    assert field_error(driver, "name"), (
        "Django accepted a name longer than 150 characters."
    )


# ------------------------------------------------------------
# 11.6 — Minimum name length
# ------------------------------------------------------------

def test_11_6_name_below_minimum_length(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path,
        name="A"
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    assert field_error(
        driver,
        "name"
    ), (
        "A one-character name was accepted."
    )


# ------------------------------------------------------------
# 11.7 — Special characters
# ------------------------------------------------------------

def test_11_7_allowed_special_characters(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path,
        name="O'Connor-Smith"
    )

    find_field(driver, "address").clear()

    find_field(driver, "address").send_keys(
        "House 10/A, Road #5, Dhaka"
    )

    find_field(driver, "cover_letter").clear()

    find_field(driver, "cover_letter").send_keys(
        "I have 5+ years' experience. "
        "I can work with Python, Django and SQL."
    )

    submit_using_button(driver)

    assert_successful_redirect(driver)


# ------------------------------------------------------------
# 11.8 — Unicode input
# ------------------------------------------------------------

def test_11_8_unicode_input(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path,
        name="মোহাম্মদ সামি জামান"
    )

    find_field(driver, "address").clear()

    find_field(driver, "address").send_keys(
        "ঢাকা, বাংলাদেশ"
    )

    find_field(driver, "cover_letter").clear()

    find_field(driver, "cover_letter").send_keys(
        "আমি এই পদের জন্য আবেদন করতে আগ্রহী।"
    )

    submit_using_button(driver)

    assert_successful_redirect(driver)


# ------------------------------------------------------------
# 11.9 — Leading and trailing spaces
# ------------------------------------------------------------

def test_11_9_leading_trailing_spaces(
    driver,
    open_application_form,
    tmp_path
):

    email = unique_email()

    fill_valid_application(
        driver,
        tmp_path,
        name="  Mohammad Sami Zaman  "
    )

    find_field(driver, "email").clear()

    find_field(driver, "email").send_keys(
        f"  {email}  "
    )

    find_field(driver, "phone").clear()

    find_field(driver, "phone").send_keys(
        "  01712345678  "
    )

    find_field(driver, "address").clear()

    find_field(driver, "address").send_keys(
        "  Dhaka, Bangladesh  "
    )

    submit_using_button(driver)

    assert_successful_redirect(driver)


# ------------------------------------------------------------
# 11.10 — HTML-looking input
# ------------------------------------------------------------

def test_11_10_html_looking_input(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path
    )

    payload = "<script>alert('XSS')</script>"

    find_field(driver, "cover_letter").clear()

    find_field(driver, "cover_letter").send_keys(
        payload
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    assert field_error(
        driver,
        "cover_letter"
    ), (
        "HTML-looking content was not rejected "
        "by the cover-letter validator."
    )

    executable_payloads = driver.execute_script("""
        return Array.from(document.scripts).filter(
            script => script.textContent.includes(
                "alert('XSS')"
            )
        ).length;
    """)

    assert executable_payloads == 0, (
        "The HTML-looking input appeared inside an executable script."
    )


# ------------------------------------------------------------
# 11.11 — Validation error messages
# ------------------------------------------------------------

def test_11_11_validation_error_messages(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path,
        email="not-an-email"
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "email"
    )

    assert errors, (
        "No email validation error was displayed."
    )

    assert all(
        len(message.strip()) > 0
        for message in errors
    ), (
        "An empty validation message was displayed."
    )


# ------------------------------------------------------------
# 11.12 — Field-level error display
# ------------------------------------------------------------

def test_11_12_error_near_invalid_field(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path
    )

    phone_field = find_field(
        driver,
        "phone"
    )

    phone_field.clear()

    phone_field.send_keys(
        "invalid-phone"
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "phone"
    )

    assert errors, (
        "Phone validation error was not displayed "
        "near the phone field.\n"
        f"Page text: {body_text(driver)[:1000]}"
    )


# ------------------------------------------------------------
# 11.13 — Form reset
# ------------------------------------------------------------

def test_11_13_reset_control_not_implemented(
    driver,
    open_application_form
):

    reset_buttons = driver.find_elements(
        By.CSS_SELECTOR,
        "form.application-form button[type='reset'], "
        "form.application-form input[type='reset']"
    )

    assert not reset_buttons, (
        "A reset button exists. Update this test "
        "to check its reset behavior."
    )

    pytest.skip(
        "Not applicable: the application form "
        "does not contain a reset button."
    )


# ------------------------------------------------------------
# 11.14 — Duplicate application prevention
# ------------------------------------------------------------

def test_11_14_duplicate_application_prevention(
    driver,
    open_application_form,
    job_apply_url,
    tmp_path
):

    email = unique_email()

    # FIRST APPLICATION
    fill_valid_application(
        driver,
        tmp_path,
        email=email
    )

    submit_using_button(driver)

    assert_successful_redirect(driver)

    # SECOND APPLICATION: SAME JOB AND SAME EMAIL
    driver.get(job_apply_url)

    wait_for_page(driver)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (
                By.CSS_SELECTOR,
                "form.application-form"
            )
        )
    )

    assert_application_path(driver)

    fill_valid_application(
        driver,
        tmp_path,
        email=email
    )

    submit_using_button(driver)

    assert_job_detail_path(driver)

    assert not driver.find_elements(
        By.CSS_SELECTOR,
        "form.application-form"
    ), (
        "The duplicate application form is still displayed."
    )


# ------------------------------------------------------------
# 11.15 — CSRF token presence
# ------------------------------------------------------------

def test_11_15_csrf_token_present(
    driver,
    open_application_form
):

    csrf_inputs = driver.find_elements(
        By.CSS_SELECTOR,
        "form.application-form "
        "input[name='csrfmiddlewaretoken']"
    )

    assert csrf_inputs, (
        "CSRF token is missing from the application form."
    )

    assert csrf_inputs[0].get_attribute("value"), (
        "CSRF token input has an empty value."
    )


# ------------------------------------------------------------
# 11.16 — Submission without CSRF token
# ------------------------------------------------------------

def test_11_16_missing_csrf_token_rejected(
    driver,
    open_application_form,
    tmp_path
):

    fill_valid_application(
        driver,
        tmp_path
    )

    form = driver.find_element(
        By.CSS_SELECTOR,
        "form.application-form"
    )

    actual_path = logical_page_path(driver)

    old_time_origin = driver.execute_script(
        "return performance.timeOrigin;"
    )

    # Remove only the hidden form token.
    # The CSRF cookie is intentionally left unchanged.
    driver.execute_script("""
        const form = arguments[0];

        const token = form.querySelector(
            "input[name='csrfmiddlewaretoken']"
        );

        if (token) {
            token.remove();
        }

        form.action = new URL(
            arguments[1],
            window.location.origin
        ).href;

        form.submit();
    """, form, actual_path)

    try:
        wait_for_new_document(
            driver,
            old_time_origin
        )

    except TimeoutException as exc:
        raise AssertionError(
            "The missing-CSRF-token submission did not return "
            "a server response.\n"
            f"Logical URL: {actual_path}\n"
            f"Browser URL: {driver.current_url}"
        ) from exc

    response = body_text(driver).lower()

    assert (
        "csrf" in response
        or "403" in response
        or "forbidden" in response
    ), (
        "Django did not reject the missing CSRF token.\n"
        f"Page title: {driver.title}\n"
        f"Response: {response[:1500]}"
    )


# ------------------------------------------------------------
# 11.17 — Repeated identical words in applicant name
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "repeated_name",
    [
        "Sami Sami Sami",
        "Mohammad Mohammad Mohammad",
        "John John John John",
    ]
)
def test_11_17_repeated_words_in_name_rejected(
    driver,
    open_application_form,
    tmp_path,
    repeated_name
):

    fill_valid_application(
        driver,
        tmp_path,
        name=repeated_name
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "name"
    )

    assert errors, (
        "A name containing repeated identical words was accepted.\n"
        f"Name: {repeated_name}\n"
        f"Page text: {body_text(driver)[:1000]}"
    )


# ------------------------------------------------------------
# 11.18 — Repeated single alphabetic characters in name
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "repeated_name",
    [
        "aaaaaaaaaaaaaaaaaaaaaaaa",
        "bbbbbbbbbbbbbbbbbbbbbbbb",
        "xxxxxxxxxxxxxxxxxxxxxxxx",
        "AAAAAAAAAAAAAAAAAAAAAAAA",
    ]
)
def test_11_18_repeated_characters_in_name_rejected(
    driver,
    open_application_form,
    tmp_path,
    repeated_name
):

    fill_valid_application(
        driver,
        tmp_path,
        name=repeated_name
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "name"
    )

    assert errors, (
        "A name containing only repeated characters was accepted.\n"
        f"Name: {repeated_name}\n"
        f"Page text: {body_text(driver)[:1000]}"
    )


# ------------------------------------------------------------
# 11.19 — Valid names should not be rejected by anti-spam rules
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "valid_name",
    [
        "Mohammad Sami Zaman",
        "Abdul Karim",
        "Nurul Islam",
        "O'Connor-Smith",
        "মোহাম্মদ সামি জামান",
    ]
)
def test_11_19_legitimate_names_accepted(
    driver,
    open_application_form,
    tmp_path,
    valid_name
):

    fill_valid_application(
        driver,
        tmp_path,
        name=valid_name
    )

    submit_using_button(driver)

    assert_successful_redirect(driver)


# ------------------------------------------------------------
# 11.20 — Repeated short character patterns in name
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "invalid_name",
    [
        "AbAbAbAbAbAbAbAbAbAbAbAb",
        "abcabcabcabcabcabc",
        "xyzxyzxyzxyzxyzxyz",
        "SamiSamiSamiSamiSamiSami",
    ]
)
def test_11_20_repeated_character_patterns_rejected(
    driver,
    open_application_form,
    tmp_path,
    invalid_name
):

    fill_valid_application(
        driver,
        tmp_path,
        name=invalid_name
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "name"
    )

    assert errors, (
        "A name containing a repeated short character pattern "
        "was accepted.\n"
        f"Name: {invalid_name}\n"
        f"Page text: {body_text(driver)[:1000]}"
    )


# ------------------------------------------------------------
# 11.21 — Ascending and descending alphabetical sequences
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "invalid_name",
    [
        "ABCDEFGH",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "ZYXWVUTSRQPONMLKJIHGFEDCBA",
        (
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 5
            + "ABCDEFGHIJKLMNOPQRST"
        ),
    ]
)
def test_11_21_alphabetical_sequences_rejected(
    driver,
    open_application_form,
    tmp_path,
    invalid_name
):

    fill_valid_application(
        driver,
        tmp_path,
        name=invalid_name
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "name"
    )

    assert errors, (
        "An alphabetical sequence was accepted as an applicant name.\n"
        f"Name: {invalid_name}\n"
        f"Page text: {body_text(driver)[:1000]}"
    )


# ------------------------------------------------------------
# 11.22 — Long English consonant sequences
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "invalid_name",
    [
        "bcdfghjklmnpqrst",
        "bcdfghjkl",
        "MohammadxxxxxxxxxSami",
        "qwrtypsdfghjkl",
    ]
)
def test_11_22_long_consonant_sequences_rejected(
    driver,
    open_application_form,
    tmp_path,
    invalid_name
):

    fill_valid_application(
        driver,
        tmp_path,
        name=invalid_name
    )

    submit_and_wait(driver)

    assert_server_validation_response(driver)

    errors = field_error(
        driver,
        "name"
    )

    assert errors, (
        "A name containing a long English consonant sequence "
        "was accepted.\n"
        f"Name: {invalid_name}\n"
        f"Page text: {body_text(driver)[:1000]}"
    )
