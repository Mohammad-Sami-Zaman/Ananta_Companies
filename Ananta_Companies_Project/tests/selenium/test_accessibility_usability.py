
import json
from pathlib import Path

import pytest

from axe_selenium_python import Axe

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)


# =========================================================
# CONFIGURATION
# =========================================================

BASE_URL = "http://192.168.18.103:8000"
WAIT_TIME = 15

PUBLIC_PAGES = [
    "/",
    "/about/",
    "/recognition/",
    "/clients/",
    "/jobs/",
]


# =========================================================
# COMMON HELPER FUNCTIONS
# =========================================================

def open_page(driver, path="/"):
    """Open a page and wait until it is loaded."""

    driver.get(BASE_URL + path)

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    # Wait for fonts to finish loading when supported.
    driver.execute_async_script(
        """
        const callback = arguments[arguments.length - 1];

        if (document.fonts && document.fonts.ready) {
            document.fonts.ready.then(
                () => callback(true)
            ).catch(
                () => callback(false)
            );
        } else {
            callback(true);
        }
        """
    )


def visible_elements(driver, selector):
    """Return visible elements matching a CSS selector."""

    return [
        element
        for element in driver.find_elements(
            By.CSS_SELECTOR,
            selector
        )
        if element.is_displayed()
    ]


def get_accessible_name(driver, element):
    """Get an accessible name from common HTML attributes."""

    return driver.execute_script(
        """
        const element = arguments[0];

        const ariaLabel = element.getAttribute("aria-label");

        if (ariaLabel && ariaLabel.trim()) {
            return ariaLabel.trim();
        }

        const labelledBy =
            element.getAttribute("aria-labelledby");

        if (labelledBy) {
            const text = labelledBy
                .split(/\\s+/)
                .map(id => document.getElementById(id))
                .filter(Boolean)
                .map(node =>
                    node.innerText || node.textContent || ""
                )
                .join(" ")
                .trim();

            if (text) {
                return text;
            }
        }

        const title = element.getAttribute("title");

        if (title && title.trim()) {
            return title.trim();
        }

        const value = element.getAttribute("value");

        if (value && value.trim()) {
            return value.trim();
        }

        const image = element.querySelector("img");

        if (image && image.getAttribute("alt")) {
            return image.getAttribute("alt").trim();
        }

        return (
            element.innerText ||
            element.textContent ||
            ""
        ).trim();
        """,
        element
    )


# =========================================================
# 15.1 — KEYBOARD NAVIGATION
# Verify that users can navigate through elements using Tab.
# =========================================================

def test_15_1_keyboard_navigation(driver):

    open_page(driver, "/")

    focusable_elements = visible_elements(
        driver,
        """
        a[href],
        button:not([disabled]),
        input:not([disabled]),
        select:not([disabled]),
        textarea:not([disabled]),
        [tabindex]:not([tabindex="-1"])
        """
    )

    assert focusable_elements, (
        "No visible keyboard-focusable elements found."
    )

    body = driver.find_element(By.TAG_NAME, "body")
    body.click()

    focused_elements = set()

    for _ in range(20):

        driver.switch_to.active_element.send_keys(Keys.TAB)

        active_element = driver.switch_to.active_element

        if active_element.tag_name.lower() != "body":

            identifier = (
                active_element.tag_name,
                active_element.get_attribute("id"),
                active_element.get_attribute("name"),
                active_element.get_attribute("class"),
                active_element.get_attribute("outerHTML")[:200],
            )

            focused_elements.add(identifier)

        if len(focused_elements) >= 2:
            break

    assert len(focused_elements) >= 2, (
        "Tab key did not move focus across multiple elements."
    )

    print(
        "Keyboard navigation successful.",
        "Different focused elements:",
        len(focused_elements)
    )


# =========================================================
# 15.2 — ENTER KEY
# Verify that Enter activates links and buttons.
# =========================================================

@pytest.mark.parametrize(
    "tag_name",
    ["a", "button"],
    ids=["enter_on_link", "enter_on_button"]
)
def test_15_2_enter_key(driver, tag_name):

    open_page(driver, "/")

    if tag_name == "a":

        elements = visible_elements(
            driver,
            "a[href]:not([href=''])"
        )

        # Prevent navigation while testing the click event.
        safe_elements = elements

    else:

        elements = visible_elements(
            driver,
            "button:not([disabled])"
        )

        # Avoid submitting a form.
        safe_elements = [
            element
            for element in elements
            if element.get_attribute("type") == "button"
        ]

    if not safe_elements:
        pytest.skip(
            f"No safe visible {tag_name} available for testing."
        )

    element = safe_elements[0]

    driver.execute_script(
        """
        const element = arguments[0];

        window.__keyboardClickCount = 0;

        element.addEventListener(
            "click",
            function(event) {
                window.__keyboardClickCount++;
                event.preventDefault();
            },
            true
        );

        element.focus();
        """,
        element
    )

    element.send_keys(Keys.ENTER)

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return window.__keyboardClickCount"
        ) > 0
    )

    print(
        f"Enter successfully activated a {tag_name}."
    )


# =========================================================
# 15.3 — SPACE KEY
# Verify that Space activates a button.
# =========================================================

def test_15_3_space_key(driver):

    open_page(driver, "/")

    buttons = visible_elements(
        driver,
        "button:not([disabled])"
    )

    # Avoid submitting forms.
    safe_buttons = [
        button
        for button in buttons
        if button.get_attribute("type") == "button"
    ]

    if not safe_buttons:
        pytest.skip(
            "No safe non-submit button available for testing."
        )

    button = safe_buttons[0]

    driver.execute_script(
        """
        const button = arguments[0];

        window.__keyboardClickCount = 0;

        button.addEventListener(
            "click",
            function(event) {
                window.__keyboardClickCount++;
                event.preventDefault();
            }
        );

        button.focus();
        """,
        button
    )

    button.send_keys(Keys.SPACE)

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return window.__keyboardClickCount"
        ) > 0
    )

    print("Space key successfully activated a button.")


# =========================================================
# 15.4 — FOCUS VISIBILITY
# Verify that keyboard focus has a visible indicator.
# =========================================================

def test_15_4_focus_visibility(driver):

    open_page(driver, "/")

    driver.find_element(
        By.TAG_NAME,
        "body"
    ).click()

    driver.switch_to.active_element.send_keys(Keys.TAB)

    active_element = driver.switch_to.active_element

    result = driver.execute_script(
        """
        const element = arguments[0];

        const style = window.getComputedStyle(element);

        const outlineVisible =
            style.outlineStyle !== "none" &&
            parseFloat(style.outlineWidth) > 0 &&
            style.outlineColor !== "transparent" &&
            style.outlineColor !== "rgba(0, 0, 0, 0)";

        const boxShadowVisible =
            style.boxShadow !== "none" &&
            style.boxShadow !== "rgba(0, 0, 0, 0)";

        return {
            tag: element.tagName,
            focusVisible: element.matches(":focus-visible"),
            outline: style.outline,
            boxShadow: style.boxShadow,
            hasIndicator:
                outlineVisible || boxShadowVisible
        };
        """,
        active_element
    )

    print("Focus indicator details:", result)

    assert result["focusVisible"], (
        "The active element is not recognized as "
        "keyboard focus-visible."
    )

    assert result["hasIndicator"], (
        "No visible focus outline or box-shadow detected."
    )


# =========================================================
# 15.5 — FORM LABELS
# Verify that visible form controls have accessible labels.
# =========================================================

def test_15_5_form_labels(driver):

    open_page(driver, "/jobs/")

    fields = driver.find_elements(
        By.CSS_SELECTOR,
        """
        input:not([type='hidden'])
              :not([type='submit'])
              :not([type='button'])
              :not([type='reset']),
        select,
        textarea
        """.replace("\n", "").replace(" ", "")
    )

    visible_fields = [
        field
        for field in fields
        if field.is_displayed()
    ]

    if not visible_fields:
        pytest.skip(
            "No visible form fields found on the jobs page."
        )

    unlabeled_fields = []

    for field in visible_fields:

        has_label = driver.execute_script(
            """
            const field = arguments[0];

            const id = field.id;

            const explicitLabel = id
                ? document.querySelector(
                    `label[for="${CSS.escape(id)}"]`
                )
                : null;

            const wrappingLabel = field.closest("label");

            const ariaLabel =
                field.getAttribute("aria-label");

            const labelledBy =
                field.getAttribute("aria-labelledby");

            const explicitText =
                explicitLabel &&
                explicitLabel.innerText.trim();

            const wrappingText =
                wrappingLabel &&
                wrappingLabel.innerText.trim();

            let labelledByText = false;

            if (labelledBy) {
                labelledByText = labelledBy
                    .split(/\\s+/)
                    .some(id => {
                        const node =
                            document.getElementById(id);

                        return node &&
                            (node.innerText ||
                             node.textContent).trim();
                    });
            }

            return Boolean(
                explicitText ||
                wrappingText ||
                (ariaLabel && ariaLabel.trim()) ||
                labelledByText
            );
            """,
            field
        )

        if not has_label:

            unlabeled_fields.append({
                "tag": field.tag_name,
                "type": field.get_attribute("type"),
                "name": field.get_attribute("name"),
                "id": field.get_attribute("id")
            })

    print("Visible form fields:", len(visible_fields))
    print("Unlabeled fields:", unlabeled_fields)

    assert not unlabeled_fields, (
        f"Form fields without accessible labels: "
        f"{unlabeled_fields}"
    )


# =========================================================
# 15.6 — IMAGE ALT TEXT
# Verify that every image has an alt attribute.
# Empty alt is allowed for decorative images.
# =========================================================

@pytest.mark.parametrize("page", PUBLIC_PAGES)
def test_15_6_image_alt_text(driver, page):

    open_page(driver, page)

    images = driver.find_elements(
        By.TAG_NAME,
        "img"
    )

    missing_alt = []

    for image in images:

        alt_attribute = image.get_attribute("alt")

        if alt_attribute is None:

            missing_alt.append(
                image.get_attribute("src")
            )

    print(
        f"Page: {page} | "
        f"Images: {len(images)} | "
        f"Missing alt: {len(missing_alt)}"
    )

    assert not missing_alt, (
        f"Images without alt attributes on {page}: "
        f"{missing_alt}"
    )


# =========================================================
# 15.7 — BUTTON ACCESSIBLE NAMES
# Verify that visible buttons have understandable names.
# =========================================================

@pytest.mark.parametrize("page", PUBLIC_PAGES)
def test_15_7_button_names(driver, page):

    open_page(driver, page)

    buttons = visible_elements(
        driver,
        """
        button,
        input[type='button'],
        input[type='submit'],
        input[type='reset'],
        [role='button']
        """
    )

    unnamed_buttons = []

    for button in buttons:

        try:

            accessible_name = get_accessible_name(
                driver,
                button
            )

            if not accessible_name:

                unnamed_buttons.append(
                    button.get_attribute("outerHTML")
                )

        except StaleElementReferenceException:
            continue

    print(
        f"Page: {page} | "
        f"Buttons checked: {len(buttons)} | "
        f"Unnamed buttons: {len(unnamed_buttons)}"
    )

    assert not unnamed_buttons, (
        f"Buttons without accessible names on {page}: "
        f"{unnamed_buttons}"
    )


# =========================================================
# 15.8 — HEADING HIERARCHY
# Verify that pages have an H1 and meaningful headings.
#
# Skipped heading levels are reported as warnings.
# A heading level jump is not automatically a WCAG failure.
# =========================================================

@pytest.mark.parametrize("page", PUBLIC_PAGES)
def test_15_8_heading_hierarchy(driver, page):

    open_page(driver, page)

    headings = driver.find_elements(
        By.CSS_SELECTOR,
        "h1, h2, h3, h4, h5, h6"
    )

    visible_headings = [
        heading
        for heading in headings
        if heading.is_displayed()
    ]

    heading_levels = []

    print("\n")
    print("=" * 70)
    print(f"HEADING HIERARCHY TEST: {page}")
    print("=" * 70)

    # Collect visible heading information.
    for heading in visible_headings:

        level = int(heading.tag_name[1])

        heading_text = heading.text.strip()

        heading_levels.append({
            "level": level,
            "text": heading_text,
            "element": heading
        })

    print("\nHEADING STRUCTURE:")

    for item in heading_levels:

        print(
            f"H{item['level']}: "
            f"{item['text'] if item['text'] else '[EMPTY HEADING]'}"
        )

    # Check whether the page contains headings.
    assert heading_levels, (
        f"No visible headings found on {page}."
    )

    # Check whether the page contains an H1.
    h1_headings = [
        item for item in heading_levels
        if item["level"] == 1
    ]

    assert h1_headings, (
        f"No visible H1 heading found on {page}."
    )

    print("\nH1 CHECK: PASSED")

    # Identify empty headings.
    empty_headings = [
        item for item in heading_levels
        if not item["text"]
    ]

    if empty_headings:

        print("\n")
        print("=" * 70)
        print("EMPTY HEADING DIAGNOSTICS")
        print("=" * 70)

        for index, item in enumerate(empty_headings, start=1):

            heading = item["element"]

            print(f"\nEMPTY HEADING #{index}")

            print("Heading level:", item["level"])

            print(
                "Class:",
                heading.get_attribute("class")
            )

            print(
                "ID:",
                heading.get_attribute("id")
            )

            print(
                "ARIA label:",
                heading.get_attribute("aria-label")
            )

            print(
                "Text content:",
                heading.get_attribute("textContent")
            )

            print("\nOUTER HTML:")

            print(
                heading.get_attribute("outerHTML")
            )

            parent = heading.find_element(
                By.XPATH,
                ".."
            )

            print("\nPARENT HTML:")

            print(
                parent.get_attribute("outerHTML")
            )

            print("\n" + "-" * 70)

    # Fail if empty headings exist.
    assert not empty_headings, (
        f"Empty headings found on {page}: "
        f"{len(empty_headings)} elements. "
        "Check the diagnostic HTML printed above."
    )

    print("\nEMPTY HEADING CHECK: PASSED")

    # Check heading-level sequence.
    skipped_levels = []

    previous_level = heading_levels[0]["level"]

    for item in heading_levels[1:]:

        current_level = item["level"]

        if current_level > previous_level + 1:

            skipped_levels.append({
                "previous": previous_level,
                "current": current_level,
                "heading": item["text"]
            })

        previous_level = current_level

    if skipped_levels:

        print("\nWARNING: HEADING LEVEL JUMPS DETECTED")

        for issue in skipped_levels:

            print(
                f"H{issue['previous']} -> "
                f"H{issue['current']}: "
                f"{issue['heading']}"
            )

    else:

        print("\nHEADING HIERARCHY: SEQUENTIAL")

    print("\n" + "=" * 70)
    print(f"TEST COMPLETED: {page}")
    print("=" * 70)


