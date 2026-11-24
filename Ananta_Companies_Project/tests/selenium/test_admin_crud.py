
import uuid
import time

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    StaleElementReferenceException,
    ElementClickInterceptedException,
    NoSuchElementException,
)

from test_admin_authentication import login_as_admin


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"

ADMIN_PREFIX = f"{BASE_URL}/control-ajan/any-routes"

JOBS_URL = f"{ADMIN_PREFIX}/jobs/"
JOB_ADD_URL = f"{ADMIN_PREFIX}/jobs/add/"

NEWS_URL = f"{ADMIN_PREFIX}/news/"
NEWS_ADD_URL = f"{ADMIN_PREFIX}/news/add/"

RECOGNITION_URL = f"{ADMIN_PREFIX}/recognition/"
RECOGNITION_ADD_URL = f"{ADMIN_PREFIX}/recognition/add/"

ACTIVITIES_URL = f"{ADMIN_PREFIX}/activities/"
ACTIVITY_ADD_URL = f"{ADMIN_PREFIX}/activities/add/"

# Public website URLs.
PUBLIC_JOBS_URL = f"{BASE_URL}/jobs/"
PUBLIC_NEWS_URL = f"{BASE_URL}/news/"
PUBLIC_RECOGNITION_URL = f"{BASE_URL}/recognition/"
PUBLIC_ACTIVITIES_URL = f"{BASE_URL}/activities/"

WAIT_TIME = 15


# ============================================================
# COMMON HELPERS
# ============================================================

def unique_text(prefix):
    """Return a unique record name for each test."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def wait_for_page(driver):
    """Wait until the browser finishes loading the page."""
    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )


def open_page(driver, url):
    """Open a URL directly and wait for page loading."""
    driver.get(url)
    wait_for_page(driver)


def login_admin(driver, admin_credentials):
    """Log in using the shared authentication helper."""
    login_as_admin(driver, admin_credentials)
    wait_for_page(driver)


def get_body_text(driver):
    """Read the current body text."""
    try:
        return driver.find_element(
            By.TAG_NAME,
            "body"
        ).text
    except StaleElementReferenceException:
        return driver.find_element(
            By.TAG_NAME,
            "body"
        ).text


def wait_for_text(driver, expected_text):
    """
    Wait for a message without retaining stale WebElements.
    """

    def message_is_visible(d):
        try:
            body = d.find_element(By.TAG_NAME, "body")
            return expected_text in body.text
        except StaleElementReferenceException:
            return False
        except NoSuchElementException:
            return False

    WebDriverWait(driver, WAIT_TIME).until(
        message_is_visible
    )


def fill_text(driver, field_id, value):
    """Find a form field, clear it, and enter a value."""

    field = WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of_element_located(
            (By.ID, field_id)
        )
    )

    field.clear()
    field.send_keys(str(value))


def safe_click(driver, element):
    """
    Scroll an element into view and click it.

    JavaScript click is used only if the normal Selenium click
    is intercepted. The element must still be present and enabled.
    """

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

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: element.is_displayed() and element.is_enabled()
    )

    try:
        element.click()

    except ElementClickInterceptedException:
        # Re-check that the element still exists and is enabled.
        if not element.is_displayed() or not element.is_enabled():
            raise

        driver.execute_script(
            "arguments[0].click();",
            element
        )


def submit_form(driver):
    """
    Submit the visible form.

    First try a normal user-like click. If the button is intercepted,
    use requestSubmit(), which preserves browser form validation.
    """

    form = WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "form")
        )
    )

    buttons = form.find_elements(
        By.CSS_SELECTOR,
        "button[type='submit'], input[type='submit']"
    )

    if not buttons:
        buttons = form.find_elements(
            By.CSS_SELECTOR,
            "button:not([type]), input[type='submit']"
        )

    assert buttons, "No submit button was found in the form."

    button = buttons[0]

    driver.execute_script(
        """
        arguments[0].scrollIntoView({
            behavior: 'instant',
            block: 'center'
        });
        """,
        button
    )

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: button.is_displayed() and button.is_enabled()
    )

    try:
        button.click()

    except ElementClickInterceptedException:
        # requestSubmit() triggers native HTML validation.
        driver.execute_script(
            """
            const form = arguments[0];
            const button = arguments[1];

            if (form.requestSubmit) {
                form.requestSubmit(button);
            } else {
                button.click();
            }
            """,
            form,
            button
        )


def exact_record_exists(driver, record_name):
    """
    Check whether an exact record name is visible.

    This prevents the old name from being incorrectly detected
    inside a new name such as OriginalName_Updated.
    """

    try:
        body_text = get_body_text(driver)

        if any(
            line.strip() == record_name
            for line in body_text.splitlines()
        ):
            return True

        exact_elements = driver.find_elements(
            By.XPATH,
            "//*[normalize-space(text())=$name]"
            .replace("$name", repr(record_name))
        )

        return bool(exact_elements)

    except StaleElementReferenceException:
        return False


def record_exists_on_page(driver, record_name):
    """Backward-compatible exact record check."""
    return exact_record_exists(driver, record_name)


def assert_record_visible(driver, record_name):
    """Wait until the exact record name appears."""

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: exact_record_exists(d, record_name)
    )


def assert_record_not_visible(driver, record_name):
    """Wait until the exact record name disappears."""

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: not exact_record_exists(d, record_name)
    )


def find_record_row(driver, record_name):
    """
    Find the container holding a record and its action links.

    Supports:
    - HTML table rows
    - list items
    - article/card layouts
    - div-based admin lists
    """

    def locate_record(d):
        try:
            exact_matches = d.find_elements(
                By.XPATH,
                "//*[normalize-space(text())=$name]"
                .replace("$name", repr(record_name))
            )

            for match in exact_matches:
                current = match

                # Search a limited number of ancestors for action links.
                for _ in range(8):
                    try:
                        actions = current.find_elements(
                            By.XPATH,
                            ".//a | .//button"
                        )

                        action_texts = [
                            action.text.strip().lower()
                            for action in actions
                            if action.is_displayed()
                        ]

                        action_hrefs = [
                            (
                                action.get_attribute("href") or ""
                            ).lower()
                            for action in actions
                        ]

                        has_edit = (
                            any("edit" in value for value in action_texts)
                            or any("edit" in value for value in action_hrefs)
                        )

                        has_delete = (
                            any("delete" in value for value in action_texts)
                            or any("delete" in value for value in action_hrefs)
                        )

                        if has_edit or has_delete:
                            return current

                        current = current.find_element(
                            By.XPATH,
                            ".."
                        )

                    except (
                        NoSuchElementException,
                        StaleElementReferenceException
                    ):
                        break

            # Fallback for table rows.
            rows = d.find_elements(
                By.XPATH,
                "//tr[contains(normalize-space(.), "
                + repr(record_name)
                + ")]"
            )

            for row in rows:
                if row.is_displayed():
                    return row

            # Fallback for list/card structures.
            containers = d.find_elements(
                By.XPATH,
                "//*[self::li or self::article or self::tr]"
            )

            for container in containers:
                if (
                    container.is_displayed()
                    and record_name in container.text
                ):
                    return container

            return False

        except StaleElementReferenceException:
            return False

    return WebDriverWait(driver, WAIT_TIME).until(
        locate_record
    )


def find_action_link(container, action_name):
    """Find an Edit/Delete link or button inside a record container."""

    action_name = action_name.lower()

    elements = container.find_elements(
        By.XPATH,
        ".//a | .//button"
    )

    for element in elements:
        try:
            text = element.text.strip().lower()
            href = (
                element.get_attribute("href") or ""
            ).lower()

            if action_name in text or action_name in href:
                return element

        except StaleElementReferenceException:
            continue

    raise NoSuchElementException(
        f"{action_name.title()} action was not found."
    )


def click_cancel_link(driver):
    """Click Cancel or Back safely."""

    candidates = driver.find_elements(
        By.XPATH,
        """
        //a[
            normalize-space()='Cancel'
            or normalize-space()='Back'
            or contains(normalize-space(), 'Cancel')
        ]
        |
        //button[
            normalize-space()='Cancel'
            or contains(normalize-space(), 'Cancel')
        ]
        """
    )

    candidates = [
        item for item in candidates
        if item.is_displayed() and item.is_enabled()
    ]

    assert candidates, "Cancel or Back control was not found."

    safe_click(driver, candidates[0])
    wait_for_page(driver)


def click_confirm_delete(driver):
    """Click the confirmation button on a delete page."""

    buttons = driver.find_elements(
        By.XPATH,
        """
        //button[contains(
            translate(normalize-space(.),
            'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
            'abcdefghijklmnopqrstuvwxyz'),
            'delete'
        )]
        |
        //input[
            @type='submit'
            and contains(
                translate(@value,
                'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
                'abcdefghijklmnopqrstuvwxyz'),
                'delete'
            )
        ]
        """
    )

    buttons = [
        button for button in buttons
        if button.is_displayed() and button.is_enabled()
    ]

    assert buttons, "Delete confirmation button was not found."

    safe_click(driver, buttons[0])


def open_edit_form(driver, list_url, record_name):
    """Open the edit page for a record."""

    open_page(driver, list_url)

    row = find_record_row(driver, record_name)

    edit_link = find_action_link(row, "edit")

    safe_click(driver, edit_link)
    wait_for_page(driver)


def open_delete_page(driver, list_url, record_name):
    """Open the delete confirmation page for a record."""

    open_page(driver, list_url)

    row = find_record_row(driver, record_name)

    delete_link = find_action_link(row, "delete")

    safe_click(driver, delete_link)
    wait_for_page(driver)


def has_form_validation_error(driver):
    """
    Check native HTML validation and Django-rendered errors.
    """

    native_invalid = driver.execute_script(
        """
        const form = document.querySelector('form');

        if (!form) {
            return false;
        }

        return Array.from(form.elements).some(
            element => element.willValidate && !element.validity.valid
        );
        """
    )

    django_errors = driver.find_elements(
        By.CSS_SELECTOR,
        ".field-error, .errorlist, .invalid-feedback"
    )

    visible_django_errors = any(
        error.is_displayed() and error.text.strip()
        for error in django_errors
    )

    body = get_body_text(driver).lower()

    text_errors = (
        "this field is required" in body
        or "ensure this value is greater than or equal to" in body
        or "enter a whole number" in body
        or "required" in body
    )

    return (
        native_invalid
        or visible_django_errors
        or text_errors
    )


# ============================================================
# RECORD CREATION HELPERS
# ============================================================

def create_job(driver, title):
    open_page(driver, JOB_ADD_URL)

    fill_text(driver, "id_title", title)
    fill_text(driver, "id_department", "Software Engineering")
    fill_text(driver, "id_location", "Dhaka")
    fill_text(driver, "id_vacancy", "2")
    fill_text(driver, "id_salary", "Negotiable")
    fill_text(
        driver,
        "id_description",
        "Selenium automated test job description."
    )
    fill_text(
        driver,
        "id_requirements",
        "Python, Django and Selenium."
    )

    submit_form(driver)


def create_news(driver, title):
    open_page(driver, NEWS_ADD_URL)

    fill_text(driver, "id_title", title)
    fill_text(
        driver,
        "id_describtion",
        "Selenium automated news description."
    )

    submit_form(driver)


def create_recognition(driver, name):
    open_page(driver, RECOGNITION_ADD_URL)

    fill_text(driver, "id_name", name)
    fill_text(
        driver,
        "id_description",
        "Selenium automated recognition description."
    )

    submit_form(driver)


def create_activity(driver, name):
    open_page(driver, ACTIVITY_ADD_URL)

    fill_text(driver, "id_name", name)
    fill_text(
        driver,
        "id_description",
        "Selenium automated activity description."
    )

    submit_form(driver)


# ============================================================
# CATEGORY 9.1 — JOB CREATION
# ============================================================

def test_9_1_job_creation(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_Job")

    create_job(driver, title)

    wait_for_text(driver, "Job posted successfully.")

    open_page(driver, JOBS_URL)

    assert_record_visible(driver, title)


# ============================================================
# CATEGORY 9.2 — JOB LISTING
# ============================================================

def test_9_2_job_listing(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_Job_Listing")

    create_job(driver, title)

    wait_for_text(driver, "Job posted successfully.")

    open_page(driver, JOBS_URL)

    assert_record_visible(driver, title)


# ============================================================
# CATEGORY 9.3 — JOB EDITING
# ============================================================

def test_9_3_job_editing(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_Job_Edit")
    updated_title = unique_text("Selenium_Job_Updated")

    create_job(driver, title)

    wait_for_text(driver, "Job posted successfully.")

    open_edit_form(driver, JOBS_URL, title)

    fill_text(driver, "id_title", updated_title)

    submit_form(driver)

    wait_for_text(driver, "Job updated successfully.")

    open_page(driver, JOBS_URL)

    assert_record_visible(driver, updated_title)
    assert_record_not_visible(driver, title)


# ============================================================
# CATEGORY 9.4 — JOB DELETION
# ============================================================

def test_9_4_job_deletion(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_Job_Delete")

    create_job(driver, title)

    wait_for_text(driver, "Job posted successfully.")

    open_page(driver, JOBS_URL)

    row = find_record_row(driver, title)

    delete_button = row.find_element(
        By.CSS_SELECTOR,
        "button.action-delete"
    )

    safe_click(driver, delete_button)

    alert = WebDriverWait(driver, WAIT_TIME).until(
        EC.alert_is_present()
    )

    alert.accept()

    wait_for_text(driver, "Job deleted successfully.")

    open_page(driver, JOBS_URL)

    assert_record_not_visible(driver, title)


# ============================================================
# CATEGORY 9.5 — NEWS CREATION
# ============================================================

def test_9_5_news_creation(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_News")

    create_news(driver, title)

    wait_for_text(driver, "News added successfully.")

    open_page(driver, NEWS_URL)

    assert_record_visible(driver, title)


# ============================================================
# CATEGORY 9.6 — NEWS LISTING
# ============================================================

def test_9_6_news_listing(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_News_Listing")

    create_news(driver, title)

    wait_for_text(driver, "News added successfully.")

    open_page(driver, NEWS_URL)

    assert_record_visible(driver, title)


# ============================================================
# CATEGORY 9.7 — NEWS EDITING
# ============================================================

def test_9_7_news_editing(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_News_Edit")
    updated_title = unique_text("Selenium_News_Updated")

    create_news(driver, title)

    wait_for_text(driver, "News added successfully.")

    open_edit_form(driver, NEWS_URL, title)

    fill_text(driver, "id_title", updated_title)

    submit_form(driver)

    wait_for_text(driver, "News updated successfully.")

    open_page(driver, NEWS_URL)

    assert_record_visible(driver, updated_title)
    assert_record_not_visible(driver, title)


# ============================================================
# CATEGORY 9.8 — NEWS DELETION
# ============================================================

def test_9_8_news_deletion(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_News_Delete")

    create_news(driver, title)

    wait_for_text(driver, "News added successfully.")

    open_delete_page(driver, NEWS_URL, title)

    assert "Are you sure" in get_body_text(driver)

    click_confirm_delete(driver)

    wait_for_text(driver, "News deleted successfully.")

    open_page(driver, NEWS_URL)

    assert_record_not_visible(driver, title)


# ============================================================
# CATEGORY 9.9 — RECOGNITION CREATION
# ============================================================

def test_9_9_recognition_creation(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Recognition")

    create_recognition(driver, name)

    wait_for_text(driver, "Recognition added successfully.")

    open_page(driver, RECOGNITION_URL)

    assert_record_visible(driver, name)


# ============================================================
# CATEGORY 9.10 — RECOGNITION LISTING
# ============================================================

def test_9_10_recognition_listing(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Recognition_Listing")

    create_recognition(driver, name)

    wait_for_text(driver, "Recognition added successfully.")

    open_page(driver, RECOGNITION_URL)

    assert_record_visible(driver, name)


# ============================================================
# CATEGORY 9.11 — RECOGNITION EDITING
# ============================================================

def test_9_11_recognition_editing(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Recognition_Edit")
    updated_name = unique_text("Selenium_Recognition_Updated")

    create_recognition(driver, name)

    wait_for_text(driver, "Recognition added successfully.")

    open_edit_form(driver, RECOGNITION_URL, name)

    fill_text(driver, "id_name", updated_name)

    submit_form(driver)

    wait_for_text(driver, "Recognition updated successfully.")

    open_page(driver, RECOGNITION_URL)

    assert_record_visible(driver, updated_name)
    assert_record_not_visible(driver, name)


# ============================================================
# CATEGORY 9.12 — RECOGNITION DELETION
# ============================================================

def test_9_12_recognition_deletion(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Recognition_Delete")

    create_recognition(driver, name)

    wait_for_text(driver, "Recognition added successfully.")

    open_delete_page(driver, RECOGNITION_URL, name)

    assert "Are you sure" in get_body_text(driver)

    click_confirm_delete(driver)

    wait_for_text(driver, "Recognition deleted successfully.")

    open_page(driver, RECOGNITION_URL)

    assert_record_not_visible(driver, name)


# ============================================================
# CATEGORY 9.13 — ACTIVITY CREATION
# ============================================================

def test_9_13_activity_creation(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Activity")

    create_activity(driver, name)

    wait_for_text(driver, "Activity added successfully.")

    open_page(driver, ACTIVITIES_URL)

    assert_record_visible(driver, name)


# ============================================================
# CATEGORY 9.14 — ACTIVITY LISTING
# ============================================================

def test_9_14_activity_listing(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Activity_Listing")

    create_activity(driver, name)

    wait_for_text(driver, "Activity added successfully.")

    open_page(driver, ACTIVITIES_URL)

    assert_record_visible(driver, name)


# ============================================================
# CATEGORY 9.15 — ACTIVITY EDITING
# ============================================================

def test_9_15_activity_editing(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Activity_Edit")
    updated_name = unique_text("Selenium_Activity_Updated")

    create_activity(driver, name)

    wait_for_text(driver, "Activity added successfully.")

    open_edit_form(driver, ACTIVITIES_URL, name)

    fill_text(driver, "id_name", updated_name)

    submit_form(driver)

    wait_for_text(driver, "Activity updated successfully.")

    open_page(driver, ACTIVITIES_URL)

    assert_record_visible(driver, updated_name)
    assert_record_not_visible(driver, name)


# ============================================================
# CATEGORY 9.16 — ACTIVITY DELETION
# ============================================================

def test_9_16_activity_deletion(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Activity_Delete")

    create_activity(driver, name)

    wait_for_text(driver, "Activity added successfully.")

    open_delete_page(driver, ACTIVITIES_URL, name)

    assert "Are you sure" in get_body_text(driver)

    click_confirm_delete(driver)

    wait_for_text(driver, "Activity deleted successfully.")

    open_page(driver, ACTIVITIES_URL)

    assert_record_not_visible(driver, name)


# ============================================================
# CATEGORY 9.17 — REQUIRED FIELDS
# ============================================================

def test_9_17_job_required_fields(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    open_page(driver, JOB_ADD_URL)

    # Do not enter title, description, or requirements.
    submit_form(driver)

    assert has_form_validation_error(driver), (
        "Required-field validation was not displayed."
    )


# ============================================================
# CATEGORY 9.18 — INVALID DATA
# ============================================================

def test_9_18_invalid_job_vacancy(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    open_page(driver, JOB_ADD_URL)

    title = unique_text("Invalid_Job")

    fill_text(driver, "id_title", title)
    fill_text(driver, "id_vacancy", "-5")
    fill_text(
        driver,
        "id_description",
        "Invalid vacancy test."
    )
    fill_text(
        driver,
        "id_requirements",
        "Invalid vacancy test requirements."
    )

    submit_form(driver)

    assert has_form_validation_error(driver), (
        "Invalid vacancy value was not rejected."
    )


# ============================================================
# CATEGORY 9.19 — SUCCESS / CONFIRMATION MESSAGES
# ============================================================

def test_9_19_confirmation_messages(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_Confirmation")

    create_news(driver, title)

    wait_for_text(driver, "News added successfully.")

    assert "News added successfully." in get_body_text(driver)


# ============================================================
# CATEGORY 9.20 — CANCEL OPERATION
# ============================================================

def test_9_20_cancel_job_creation(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    title = unique_text("Selenium_Cancelled_Job")

    open_page(driver, JOB_ADD_URL)

    fill_text(driver, "id_title", title)

    click_cancel_link(driver)

    open_page(driver, JOBS_URL)

    assert_record_not_visible(driver, title)


# ============================================================
# CATEGORY 9.21 — DELETE CONFIRMATION / CANCEL DELETE
# ============================================================

def test_9_21_cancel_delete_activity(driver, admin_credentials):
    login_admin(driver, admin_credentials)

    name = unique_text("Selenium_Cancel_Delete")

    create_activity(driver, name)

    wait_for_text(driver, "Activity added successfully.")

    open_delete_page(driver, ACTIVITIES_URL, name)

    assert name in get_body_text(driver)

    # Cancel instead of confirming deletion.
    click_cancel_link(driver)

    open_page(driver, ACTIVITIES_URL)

    assert_record_visible(driver, name)


# ============================================================
# CATEGORY 9.22 — PUBLIC PAGE DATA CONSISTENCY
# ============================================================

@pytest.mark.parametrize(
    (
        "create_function",
        "admin_list_url",
        "public_url",
        "record_prefix",
        "success_message",
    ),
    [
        (
            create_job,
            JOBS_URL,
            PUBLIC_JOBS_URL,
            "Selenium_Public_Job",
            "Job posted successfully.",
        ),
        (
            create_news,
            NEWS_URL,
            PUBLIC_NEWS_URL,
            "Selenium_Public_News",
            "News added successfully.",
        ),
        (
            create_recognition,
            RECOGNITION_URL,
            PUBLIC_RECOGNITION_URL,
            "Selenium_Public_Recognition",
            "Recognition added successfully.",
        ),
        (
            create_activity,
            ACTIVITIES_URL,
            PUBLIC_ACTIVITIES_URL,
            "Selenium_Public_Activity",
            "Activity added successfully.",
        ),
    ],
)
def test_9_22_public_page_data_consistency(
    driver,
    admin_credentials,
    create_function,
    admin_list_url,
    public_url,
    record_prefix,
    success_message,
):
    login_admin(driver, admin_credentials)

    record_name = unique_text(record_prefix)

    # Step 1: Create a record from the admin panel.
    create_function(driver, record_name)

    wait_for_text(driver, success_message)

    # Step 2: Check the admin listing.
    open_page(driver, admin_list_url)

    assert_record_visible(driver, record_name)

    # Step 3: Check the public page.
    open_page(driver, public_url)

    assert_record_visible(driver, record_name)
