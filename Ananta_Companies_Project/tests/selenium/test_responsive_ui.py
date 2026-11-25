
import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import (
    TimeoutException,
    StaleElementReferenceException,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"

ADMIN_PREFIX = "/control-ajan/any-routes/"
ADMIN_LOGIN_URL = BASE_URL + ADMIN_PREFIX + "admin_login/"
ADMIN_DASHBOARD_URL = BASE_URL + ADMIN_PREFIX + "dashboard/"

WAIT_TIME = 20

HOME_VIEWPORTS = [
    (1920, 1080, "desktop_1920x1080"),
    (1366, 768, "laptop_1366x768"),
    (1280, 720, "small_laptop_1280x720"),
    (1024, 768, "tablet_landscape_1024x768"),
    (768, 1024, "tablet_portrait_768x1024"),
    (430, 932, "mobile_large_430x932"),
    (390, 844, "mobile_standard_390x844"),
    (360, 800, "mobile_small_360x800"),
]

ADMIN_VIEWPORTS = [
    (1366, 768, "desktop_1366x768"),
    (1024, 768, "tablet_landscape_1024x768"),
    (768, 1024, "tablet_portrait_768x1024"),
    (430, 932, "mobile_large_430x932"),
    (390, 844, "mobile_standard_390x844"),
    (360, 800, "mobile_small_360x800"),
]


# ============================================================
# GENERAL HELPERS
# ============================================================

def wait_for_page(driver):
    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )


def open_url(driver, path):
    driver.get(BASE_URL + path)
    wait_for_page(driver)


def set_viewport(driver, width, height):
    """
    Set the actual Chrome viewport using Chrome DevTools Protocol.
    """

    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {
            "width": width,
            "height": height,
            "deviceScaleFactor": 1,
            "mobile": False,
        },
    )

    driver.set_window_size(width, height)

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: (
            d.execute_script("return window.innerWidth") == width
            and d.execute_script("return window.innerHeight") == height
        )
    )

    actual = driver.execute_script(
        """
        return {
            width: window.innerWidth,
            height: window.innerHeight
        };
        """
    )

    assert actual["width"] == width, (
        f"Viewport width mismatch: expected {width}, "
        f"got {actual['width']}"
    )

    assert actual["height"] == height, (
        f"Viewport height mismatch: expected {height}, "
        f"got {actual['height']}"
    )


def visible_elements(driver, selector):
    return [
        element
        for element in driver.find_elements(
            By.CSS_SELECTOR, selector
        )
        if element.is_displayed()
    ]


def get_element_rect(driver, element):
    return driver.execute_script(
        """
        const r = arguments[0].getBoundingClientRect();

        return {
            left: r.left,
            right: r.right,
            top: r.top,
            bottom: r.bottom,
            width: r.width,
            height: r.height
        };
        """,
        element,
    )


def assert_no_horizontal_overflow(driver, label="page"):
    result = driver.execute_script(
        """
        return {
            viewport: window.innerWidth,
            document: document.documentElement.scrollWidth,
            body: document.body.scrollWidth
        };
        """
    )

    assert result["document"] <= result["viewport"] + 1, (
        f"Horizontal overflow detected in {label}. "
        f"Viewport={result['viewport']}, "
        f"document={result['document']}, "
        f"body={result['body']}"
    )


def assert_element_fits_viewport(
    driver,
    element,
    width,
    description,
    tolerance=2,
):
    rect = get_element_rect(driver, element)

    assert rect["left"] >= -tolerance, (
        f"{description} extends beyond the left edge. "
        f"Left={rect['left']}, viewport={width}"
    )

    assert rect["right"] <= width + tolerance, (
        f"{description} extends beyond the right edge. "
        f"Right={rect['right']}, viewport={width}"
    )


# ============================================================
# IMAGE / MEDIA OVERFLOW HELPER
# ============================================================

def get_media_overflow_information(driver, element):
    """
    Calculate the visible portion of an image or video.

    This accounts for clipping ancestors such as carousel tracks.
    """

    return driver.execute_script(
        """
        const element = arguments[0];
        const rect = element.getBoundingClientRect();

        let clipLeft = 0;
        let clipRight = window.innerWidth;
        let clipTop = 0;
        let clipBottom = window.innerHeight;

        let parent = element.parentElement;
        let clippingAncestors = [];

        while (parent && parent !== document.documentElement) {
            const style = window.getComputedStyle(parent);

            const clipsX = [
                "hidden", "clip", "auto", "scroll"
            ].includes(style.overflowX);

            const clipsY = [
                "hidden", "clip", "auto", "scroll"
            ].includes(style.overflowY);

            if (clipsX || clipsY) {
                const parentRect = parent.getBoundingClientRect();

                if (clipsX) {
                    clipLeft = Math.max(
                        clipLeft, parentRect.left
                    );

                    clipRight = Math.min(
                        clipRight, parentRect.right
                    );
                }

                if (clipsY) {
                    clipTop = Math.max(
                        clipTop, parentRect.top
                    );

                    clipBottom = Math.min(
                        clipBottom, parentRect.bottom
                    );
                }

                clippingAncestors.push({
                    tag: parent.tagName,
                    className: String(parent.className || ""),
                    overflowX: style.overflowX,
                    overflowY: style.overflowY
                });
            }

            parent = parent.parentElement;
        }

        const visibleLeft = Math.max(rect.left, clipLeft);
        const visibleRight = Math.min(rect.right, clipRight);
        const visibleTop = Math.max(rect.top, clipTop);
        const visibleBottom = Math.min(rect.bottom, clipBottom);

        return {
            left: rect.left,
            right: rect.right,
            width: rect.width,
            viewportWidth: window.innerWidth,
            visibleLeft: visibleLeft,
            visibleRight: visibleRight,
            visibleWidth: Math.max(
                0, visibleRight - visibleLeft
            ),
            visibleTop: visibleTop,
            visibleBottom: visibleBottom,
            clippingAncestors: clippingAncestors
        };
        """,
        element,
    )


# ============================================================
# ADMIN DASHBOARD DETECTION
# ============================================================

def admin_dashboard_loaded(driver):
    """
    Detect the actual admin dashboard.

    Important:
    The website can render the dashboard at '/' after login
    through AJAX navigation.

    Therefore, the URL does not have to contain /dashboard/.
    """

    try:
        body_text = driver.find_element(
            By.TAG_NAME, "body"
        ).text

        page_title = driver.title.strip()

        # Dashboard rendered using the normal dashboard URL.
        if (
            "/dashboard/" in driver.current_url
            and visible_elements(driver, ".admin-dashboard")
        ):
            return True

        # Dashboard rendered at the homepage using AJAX.
        if (
            page_title == "Admin Dashboard"
            and "Welcome back," in body_text
            and "CONTENT MANAGEMENT" in body_text
            and "QUICK ACTIONS" in body_text
        ):
            return True

        return False

    except Exception:
        return False


# ============================================================
# ADMIN LOGIN HELPER
# ============================================================

def login_admin(driver, admin_credentials):
    """
    Log in using the custom Ananta admin login page.

    Supports both:
    1. Dashboard at /dashboard/
    2. Dashboard rendered at / through AJAX navigation
    """

    driver.get(ADMIN_LOGIN_URL)
    wait_for_page(driver)

    # Check whether login already succeeded.
    if admin_dashboard_loaded(driver):
        print("\nAdmin session already authenticated.")
        return

    if "Page not found" in driver.title:
        raise AssertionError(
            "The admin login URL returned a 404.\n"
            f"Current URL: {driver.current_url}\n"
            f"Expected URL: {ADMIN_LOGIN_URL}"
        )

    username_selectors = [
        "input[name='username']",
        "#id_username",
        "input[autocomplete='username']",
        "input[name='email']",
        "input[type='email']",
        "input[id*='user']",
    ]

    password_selectors = [
        "input[name='password']",
        "#id_password",
        "input[autocomplete='current-password']",
        "input[type='password']",
    ]

    username_field = None
    password_field = None

    # Find username field.
    for selector in username_selectors:
        elements = visible_elements(driver, selector)

        if elements:
            username_field = elements[0]
            break

    # Find password field.
    for selector in password_selectors:
        elements = visible_elements(driver, selector)

        if elements:
            password_field = elements[0]
            break

    # Fallback: inspect visible forms for a username field.
    if username_field is None:
        forms = visible_elements(driver, "form")

        for form in forms:
            candidates = form.find_elements(
                By.CSS_SELECTOR,
                "input:not([type='hidden']):not([type='password'])"
            )

            for candidate in candidates:
                if not candidate.is_displayed():
                    continue

                if not candidate.is_enabled():
                    continue

                input_type = (
                    candidate.get_attribute("type") or ""
                ).lower()

                if input_type not in [
                    "submit",
                    "button",
                    "checkbox",
                    "file",
                    "reset",
                ]:
                    username_field = candidate
                    break

            if username_field is not None:
                break

    if username_field is None or password_field is None:
        body_text = driver.find_element(
            By.TAG_NAME, "body"
        ).text[:2000]

        raise AssertionError(
            "Could not identify the admin login fields.\n"
            f"URL: {driver.current_url}\n"
            f"Title: {driver.title}\n"
            f"Page text:\n{body_text}\n"
            "Check the actual admin login template."
        )

    # Enter credentials.
    username_field.clear()
    username_field.send_keys(
        admin_credentials.username
    )

    password_field.clear()
    password_field.send_keys(
        admin_credentials.password
    )

    # Find the form containing the username field.
    login_form = username_field.find_element(
        By.XPATH, "./ancestor::form[1]"
    )

    submit_buttons = login_form.find_elements(
        By.CSS_SELECTOR,
        "button[type='submit'], input[type='submit']"
    )

    visible_submit_buttons = [
        button
        for button in submit_buttons
        if button.is_displayed() and button.is_enabled()
    ]

    if visible_submit_buttons:
        visible_submit_buttons[0].click()
    else:
        password_field.send_keys(Keys.ENTER)

    # Wait for actual dashboard content.
    try:
        WebDriverWait(driver, WAIT_TIME).until(
            admin_dashboard_loaded
        )

    except TimeoutException:
        body_text = driver.find_element(
            By.TAG_NAME, "body"
        ).text[:2000]

        raise AssertionError(
            "Admin dashboard was not detected after login.\n"
            f"Current URL: {driver.current_url}\n"
            f"Page title: {driver.title}\n"
            f"Page text:\n{body_text}"
        )

    print(
        "\nAdmin login successful."
        f"\nPage title: {driver.title}"
        f"\nCurrent URL: {driver.current_url}"
    )


# ============================================================
# 13.1 - 13.8 RESPONSIVE VIEWPORT TESTS
# ============================================================

@pytest.mark.parametrize(
    "width,height,label",
    HOME_VIEWPORTS,
    ids=[item[2] for item in HOME_VIEWPORTS],
)
def test_13_1_to_13_8_responsive_viewport_sizes(
    driver,
    width,
    height,
    label,
):
    set_viewport(driver, width, height)

    open_url(driver, "/")

    assert driver.find_element(
        By.TAG_NAME, "body"
    ).is_displayed()

    assert_no_horizontal_overflow(driver, label)


# ============================================================
# 13.9 NAVBAR RESPONSIVENESS
# ============================================================

def test_13_9_navbar_responsiveness(driver):

    for width, height, label in HOME_VIEWPORTS:

        set_viewport(driver, width, height)

        open_url(driver, "/")

        navbar_selectors = [
            "nav",
            ".navbar",
            ".main-navbar",
            "#navbar",
            "header nav",
        ]

        navbars = []

        for selector in navbar_selectors:
            navbars = visible_elements(
                driver, selector
            )

            if navbars:
                break

        assert navbars, (
            f"No visible navbar found at {label}."
        )

        rect = get_element_rect(
            driver, navbars[0]
        )

        assert rect["width"] > 0, (
            f"Navbar has zero width at {label}."
        )

        assert rect["left"] >= -2, (
            f"Navbar extends beyond the left edge at {label}."
        )

        assert rect["right"] <= width + 2, (
            f"Navbar extends beyond the right edge at {label}."
        )


# ============================================================
# 13.10 MOBILE MENU OPEN / CLOSE
# ============================================================

def test_13_10_mobile_menu_opens_and_closes(driver):

    set_viewport(driver, 390, 844)

    open_url(driver, "/")

    toggle_selectors = [
        ".navbar-toggler",
        "button[aria-label*='menu' i]",
        "button[aria-controls]",
        "[data-bs-toggle='collapse']",
        ".menu-toggle",
        ".hamburger",
        "#menu-toggle",
    ]

    toggle = None
    toggle_selector_used = None

    for selector in toggle_selectors:
        elements = visible_elements(
            driver, selector
        )

        if elements:
            toggle = elements[0]
            toggle_selector_used = selector
            break

    if toggle is None:
        pytest.skip(
            "No recognized mobile navigation toggle found."
        )

    target = (
        toggle.get_attribute("aria-controls")
        or toggle.get_attribute("data-bs-target")
    )

    menu = None

    if target:
        target = target.strip()

        if target.startswith("#"):
            target = target[1:]

        if target:
            try:
                menu = driver.find_element(
                    By.ID, target
                )
            except Exception:
                menu = None

    if menu is None:
        menu_selectors = [
            ".navbar-collapse",
            ".collapse",
            ".mobile-menu",
            ".nav-menu",
            "#navbarNav",
        ]

        for selector in menu_selectors:
            elements = driver.find_elements(
                By.CSS_SELECTOR, selector
            )

            if elements:
                menu = elements[0]
                break

    if menu is None:
        pytest.skip(
            "Menu toggle exists, but its menu container "
            "could not be identified."
        )

    initial_state = menu.is_displayed()

    toggle.click()

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: (
            d.find_element(
                By.CSS_SELECTOR,
                toggle_selector_used
            )
            and menu.is_displayed() != initial_state
        )
    )

    assert menu.is_displayed() != initial_state, (
        "Mobile menu did not change visibility after clicking."
    )

    # Re-find the toggle to avoid stale element references.
    toggle = visible_elements(
        driver, toggle_selector_used
    )[0]

    toggle.click()

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: not menu.is_displayed()
        if initial_state is False
        else menu.is_displayed()
    )

    assert menu.is_displayed() == initial_state, (
        "Mobile menu did not return to its original state."
    )


# ============================================================
# 13.11 HERO RESPONSIVENESS
# ============================================================

def test_13_11_hero_responsiveness(driver):

    hero_selectors = [
        ".ananta-home",
        ".hero",
        ".home-hero",
        ".ah-hero",
        ".ananta-hero",
        "#hero",
    ]

    for width, height, label in HOME_VIEWPORTS:

        set_viewport(driver, width, height)

        open_url(driver, "/")

        hero = None

        for selector in hero_selectors:
            elements = visible_elements(
                driver, selector
            )

            if elements:
                hero = elements[0]
                break

        if hero is None:
            pytest.skip(
                "No recognized homepage hero selector found."
            )

        assert_element_fits_viewport(
            driver,
            hero,
            width,
            f"Homepage hero at {label}",
        )


# ============================================================
# 13.12 IMAGE RESPONSIVENESS
# ============================================================

def test_13_12_images_do_not_overflow(driver):

    image_viewports = [
        (1920, 1080),
        (1366, 768),
        (1024, 768),
        (768, 1024),
        (430, 932),
        (390, 844),
        (360, 800),
    ]

    for width, height in image_viewports:

        set_viewport(driver, width, height)

        open_url(driver, "/")

        media_elements = driver.find_elements(
            By.CSS_SELECTOR, "img, video"
        )

        checked_media = 0

        for media in media_elements:

            try:
                if not media.is_displayed():
                    continue

                info = get_media_overflow_information(
                    driver, media
                )

                if info["width"] <= 0:
                    continue

                checked_media += 1

                description = (
                    media.get_attribute("alt")
                    or media.get_attribute("src")
                    or media.tag_name
                )

                # Skip media completely outside the visible area.
                if info["visibleWidth"] <= 0:
                    continue

                # The visible area must remain inside the viewport.
                assert info["visibleLeft"] >= -1, (
                    f"Media extends beyond the left viewport edge "
                    f"at {width}x{height}.\n"
                    f"Media: {description}\n"
                    f"Details: {info}"
                )

                assert info["visibleRight"] <= width + 1, (
                    f"Media extends beyond the right viewport edge "
                    f"at {width}x{height}.\n"
                    f"Media: {description}\n"
                    f"Details: {info}"
                )

            except StaleElementReferenceException:
                continue

        print(
            f"Checked {checked_media} media elements "
            f"at {width}x{height}"
        )


# ============================================================
# 13.13 TEXT RESPONSIVENESS
# ============================================================

def test_13_13_text_does_not_overflow(driver):

    text_selectors = "h1, h2, h3, h4, p, a, button, li"

    for width, height, label in HOME_VIEWPORTS:

        set_viewport(driver, width, height)

        open_url(driver, "/")

        elements = visible_elements(
            driver, text_selectors
        )

        for element in elements:

            try:
                rect = get_element_rect(
                    driver, element
                )

                if rect["width"] <= 0:
                    continue

                text = element.text.strip()[:80]

                assert rect["left"] >= -2, (
                    f"Text element extends beyond left edge "
                    f"at {label}. Text={text}"
                )

                assert rect["right"] <= width + 2, (
                    f"Text element extends beyond right edge "
                    f"at {label}. Text={text}, "
                    f"right={rect['right']}"
                )

            except StaleElementReferenceException:
                continue


# ============================================================
# 13.14 CARD RESPONSIVENESS
# ============================================================

def test_13_14_cards_fit_responsive_layout(driver):

    card_selectors = [
        ".business-unit-card",
        ".business-card",
        ".ah-process-step",
        ".stat-circle",
        ".card",
        ".ah-card",
        ".service-card",
        ".feature-card",
        ".client-card",
    ]

    for width, height, label in HOME_VIEWPORTS:

        set_viewport(driver, width, height)

        open_url(driver, "/")

        cards = []

        for selector in card_selectors:
            cards.extend(
                visible_elements(driver, selector)
            )

        # Remove duplicate elements.
        unique_cards = []
        seen_ids = set()

        for card in cards:

            try:
                element_id = card.id

                if element_id not in seen_ids:
                    seen_ids.add(element_id)
                    unique_cards.append(card)

            except StaleElementReferenceException:
                continue

        if not unique_cards:
            pytest.skip(
                "No recognized card elements found on the homepage. "
                "Check the actual homepage HTML for card classes."
            )

        for card in unique_cards:

            try:
                assert_element_fits_viewport(
                    driver,
                    card,
                    width,
                    f"Homepage card at {label}",
                )

            except StaleElementReferenceException:
                continue


# ============================================================
# 13.15 FORM RESPONSIVENESS
# ============================================================

def test_13_15_forms_remain_usable(driver):

    open_url(driver, "/jobs/")

    application_links = visible_elements(
        driver, "a[href*='/apply/']"
    )

    if not application_links:
        pytest.skip(
            "No visible job application link found on /jobs/. "
            "There may be no currently published job."
        )

    application_url = application_links[0].get_attribute(
        "href"
    )

    assert application_url, (
        "The application link has no href attribute."
    )

    form_viewports = [
        (1366, 768),
        (1024, 768),
        (768, 1024),
        (430, 932),
        (390, 844),
        (360, 800),
    ]

    for width, height in form_viewports:

        set_viewport(driver, width, height)

        driver.get(application_url)

        wait_for_page(driver)

        forms = visible_elements(
            driver, "form"
        )

        assert forms, (
            f"No visible application form at {width}x{height}."
        )

        form = forms[0]

        assert_element_fits_viewport(
            driver,
            form,
            width,
            f"Application form at {width}x{height}",
        )

        controls = form.find_elements(
            By.CSS_SELECTOR,
            "input, select, textarea, button"
        )

        visible_controls = [
            control
            for control in controls
            if control.is_displayed()
        ]

        assert visible_controls, (
            f"No visible form controls at {width}x{height}."
        )

        for control in visible_controls:

            rect = get_element_rect(
                driver, control
            )

            assert rect["left"] >= -2, (
                f"Form control extends beyond left edge "
                f"at {width}x{height}."
            )

            assert rect["right"] <= width + 2, (
                f"Form control extends beyond right edge "
                f"at {width}x{height}."
            )

            assert control.is_enabled(), (
                f"Form control is disabled at {width}x{height}."
            )


# ============================================================
# 13.16 FOOTER RESPONSIVENESS
# ============================================================

def test_13_16_footer_responsiveness(driver):

    footer_selectors = [
        ".ananta-footer",
        "footer",
    ]

    for width, height, label in HOME_VIEWPORTS:

        set_viewport(driver, width, height)

        open_url(driver, "/")

        footer = None

        for selector in footer_selectors:
            elements = visible_elements(
                driver, selector
            )

            if elements:
                footer = elements[0]
                break

        if footer is None:
            pytest.skip(
                "No visible footer found on the homepage."
            )

        assert_element_fits_viewport(
            driver,
            footer,
            width,
            f"Footer at {label}",
        )


# ============================================================
# 13.17 HORIZONTAL OVERFLOW
# ============================================================

@pytest.mark.parametrize(
    "width,height,label",
    HOME_VIEWPORTS,
    ids=[item[2] for item in HOME_VIEWPORTS],
)
def test_13_17_no_horizontal_overflow(
    driver,
    width,
    height,
    label,
):

    set_viewport(driver, width, height)

    open_url(driver, "/")

    assert_no_horizontal_overflow(
        driver, label
    )


# ============================================================
# 13.18 ADMIN DASHBOARD RESPONSIVENESS
# ============================================================

@pytest.mark.parametrize(
    "width,height,label",
    ADMIN_VIEWPORTS,
    ids=[item[2] for item in ADMIN_VIEWPORTS],
)
def test_13_18_admin_dashboard_responsiveness(
    driver,
    admin_credentials,
    width,
    height,
    label,
):
    """
    Test the admin dashboard at desktop, tablet and mobile sizes.
    """

    # Set viewport before opening the admin page.
    set_viewport(driver, width, height)

    # Authenticate.
    login_admin(driver, admin_credentials)

    # Verify the actual dashboard content.
    assert admin_dashboard_loaded(driver), (
        f"Admin dashboard is not visible at {label}.\n"
        f"URL: {driver.current_url}\n"
        f"Title: {driver.title}"
    )

    body_text = driver.find_element(
        By.TAG_NAME, "body"
    ).text

    assert "Welcome back," in body_text, (
        f"Dashboard welcome message missing at {label}."
    )

    assert "CONTENT MANAGEMENT" in body_text, (
        f"Content management section missing at {label}."
    )

    assert "QUICK ACTIONS" in body_text, (
        f"Quick actions section missing at {label}."
    )

    # Check the main dashboard container.
    dashboard_selectors = [
        ".admin-dashboard",
        ".admin-page-header",
        ".admin-page-header-content",
        ".admin-stat-grid",
        ".admin-stat-card",
        ".admin-management-grid",
        ".admin-management-card",
        ".admin-quick-actions",
        ".admin-logout-button",
    ]

    found_dashboard_container = False

    for selector in dashboard_selectors:

        elements = visible_elements(
            driver, selector
        )

        if selector == ".admin-dashboard" and elements:
            found_dashboard_container = True

        for element in elements:

            try:
                rect = get_element_rect(
                    driver, element
                )

                assert rect["width"] > 0, (
                    f"{selector} has zero width at {label}."
                )

                assert rect["height"] > 0, (
                    f"{selector} has zero height at {label}."
                )

                assert_element_fits_viewport(
                    driver,
                    element,
                    width,
                    f"{selector} at {label}",
                )

            except StaleElementReferenceException:
                continue

    # The dashboard may be rendered at '/' without
    # a wrapper named .admin-dashboard.
    # Do not fail solely because that wrapper is absent.
    print(
        f"\nDashboard wrapper found: {found_dashboard_container}"
    )

    # Check the entire document for horizontal overflow.
    assert_no_horizontal_overflow(
        driver,
        f"Admin dashboard at {label}",
    )

    print(
        f"\nPASSED: Admin dashboard responsiveness - {label}"
        f"\nViewport: {width} x {height}"
        f"\nCurrent URL: {driver.current_url}"
    )
