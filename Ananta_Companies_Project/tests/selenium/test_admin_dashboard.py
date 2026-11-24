
import pytest

from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ============================================================
# IMPORT CATEGORY 7 AUTHENTICATION HELPERS
# ============================================================

from tests.selenium.test_admin_authentication import (
    WAIT_TIME,
    BASE_URL,
    LOGIN_URL,
    DASHBOARD_URL,
    LOGOUT_URL,

    login_as_admin,
    is_login_page,
    is_dashboard_page,
    wait_for_dashboard,
    logout_admin,
)


# ============================================================
# ADMIN URL CONFIGURATION
# ============================================================

ADMIN_URL = (
    f"{BASE_URL}/control-ajan/any-routes/"
)


# ============================================================
# HELPER: OPEN MANAGEMENT SECTION
# ============================================================

def open_management_section(
    driver,
    section_name,
    link_text,
    expected_path
):

    wait = WebDriverWait(
        driver,
        WAIT_TIME
    )

    # --------------------------------------------------------
    # Find all management cards.
    # --------------------------------------------------------

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        ".admin-management-card"
    )

    selected_card = None

    for card in cards:

        heading = card.find_element(
            By.TAG_NAME,
            "h3"
        ).text.strip()

        if heading.casefold() == section_name.casefold():

            selected_card = card
            break

    assert selected_card is not None, (
        f"{section_name} management card was not found."
    )

    # --------------------------------------------------------
    # Find the requested link.
    # --------------------------------------------------------

    links = selected_card.find_elements(
        By.TAG_NAME,
        "a"
    )

    selected_link = None

    for link in links:

        if link.text.strip().casefold() == link_text.casefold():

            selected_link = link
            break

    assert selected_link is not None, (
        f"{link_text} link was not found."
    )

    # --------------------------------------------------------
    # Verify link destination.
    # --------------------------------------------------------

    href = selected_link.get_attribute("href")

    assert href, (
        f"{link_text} does not have an href destination."
    )

    link_path = urlparse(href).path

    assert expected_path in link_path, (
        f"Incorrect destination for {link_text}: {href}"
    )

    # --------------------------------------------------------
    # Store old page information.
    # --------------------------------------------------------

    old_body_text = driver.find_element(
        By.TAG_NAME,
        "body"
    ).text

    old_url = driver.current_url

    # --------------------------------------------------------
    # Click management link.
    # --------------------------------------------------------

    selected_link.click()

    # --------------------------------------------------------
    # Wait for navigation or dynamic content change.
    # --------------------------------------------------------

    wait.until(
        lambda browser: (
            expected_path in urlparse(
                browser.current_url
            ).path

            or browser.find_element(
                By.TAG_NAME,
                "body"
            ).text != old_body_text
        )
    )

    # --------------------------------------------------------
    # Verify destination page.
    # --------------------------------------------------------

    new_body_text = driver.find_element(
        By.TAG_NAME,
        "body"
    ).text

    new_url = driver.current_url

    assert (
        expected_path in urlparse(new_url).path
        or new_body_text != old_body_text
    ), (
        f"Navigation to {section_name} did not occur."
    )

    assert section_name.casefold() in new_body_text.casefold(), (
        f"{section_name} content was not displayed."
    )

    print(
        f"\n{section_name} management navigation verified."
    )


# ============================================================
# CATEGORY 8 — ADMINISTRATOR DASHBOARD TESTING
# ============================================================


# ------------------------------------------------------------
# 8.1 Dashboard loading
# ------------------------------------------------------------

def test_8_1_dashboard_loading(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    assert is_dashboard_page(driver), (
        "Admin dashboard was not displayed after login."
    )

    assert driver.title == "Admin Dashboard"

    body_text = driver.find_element(
        By.TAG_NAME,
        "body"
    ).text

    assert "Welcome back," in body_text

    print(
        "\nTest 8.1 PASSED: Admin dashboard loaded successfully."
    )


# ------------------------------------------------------------
# 8.2 Dashboard layout
# ------------------------------------------------------------

def test_8_2_dashboard_layout(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    # Dashboard header.
    header = driver.find_element(
        By.CSS_SELECTOR,
        ".admin-page-header"
    )

    assert header.is_displayed()

    # Dashboard headings.
    headings = driver.find_elements(
        By.CSS_SELECTOR,
        ".admin-page-header h1"
    )

    assert len(headings) == 2

    assert headings[0].text.strip() == (
        "ANANTA Companies"
    )

    assert headings[1].text.strip() == (
        "Admin Dashboard"
    )

    # Statistics cards.
    statistics = driver.find_elements(
        By.CSS_SELECTOR,
        ".admin-stat-card"
    )

    assert len(statistics) == 5

    # Management cards.
    management_cards = driver.find_elements(
        By.CSS_SELECTOR,
        ".admin-management-card"
    )

    assert len(management_cards) == 5

    # Quick actions.
    quick_actions = driver.find_elements(
        By.CSS_SELECTOR,
        ".admin-quick-actions a"
    )

    assert len(quick_actions) == 4

    print(
        "\nTest 8.2 PASSED: Dashboard layout verified."
    )


# ------------------------------------------------------------
# 8.3 Dashboard statistics
# ------------------------------------------------------------

def test_8_3_dashboard_statistics(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    expected_statistics = [
        "jobs",
        "applications",
        "news",
        "recognition",
        "activities",
    ]

    statistic_cards = driver.find_elements(
        By.CSS_SELECTOR,
        ".admin-stat-card"
    )

    actual_statistics = []

    for card in statistic_cards:

        title = card.find_element(
            By.CSS_SELECTOR,
            ".admin-stat-title"
        ).text.strip()

        number = card.find_element(
            By.CSS_SELECTOR,
            ".admin-stat-number"
        ).text.strip()

        # Normalize uppercase and lowercase labels.
        actual_statistics.append(
            title.casefold()
        )

        # Verify statistic is not empty.
        assert number != "", (
            f"{title} statistic is empty."
        )

        # Verify statistic is numeric.
        assert number.isdigit(), (
            f"Invalid statistic value for {title}: {number}"
        )

    assert actual_statistics == expected_statistics, (
        f"Expected {expected_statistics}, "
        f"but received {actual_statistics}"
    )

    print(
        "\nTest 8.3 PASSED: Dashboard statistics verified."
    )


# ------------------------------------------------------------
# 8.4 Dashboard navigation links
# ------------------------------------------------------------

def test_8_4_dashboard_navigation_links(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    expected_paths = [
        "/jobs/",
        "/applications/",
        "/news/",
        "/recognition/",
        "/activities/",
    ]

    all_links = driver.find_elements(
        By.CSS_SELECTOR,
        ".admin-stat-card a, "
        ".admin-card-actions a, "
        ".admin-management-card a, "
        ".admin-quick-actions a"
    )

    available_paths = []

    for link in all_links:

        href = link.get_attribute("href")

        if href:

            available_paths.append(
                urlparse(href).path
            )

    for expected_path in expected_paths:

        assert any(
            path.endswith(expected_path)
            for path in available_paths
        ), (
            f"Navigation link missing: {expected_path}"
        )

    print(
        "\nTest 8.4 PASSED: Dashboard navigation links verified."
    )


# ------------------------------------------------------------
# 8.5 Job management
# ------------------------------------------------------------

def test_8_5_job_management(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    open_management_section(
        driver,
        section_name="Jobs",
        link_text="Manage Jobs",
        expected_path="/jobs/"
    )


# ------------------------------------------------------------
# 8.6 Application management
# ------------------------------------------------------------

def test_8_6_application_management(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    open_management_section(
        driver,
        section_name="Applications",
        link_text="View Applications",
        expected_path="/applications/"
    )


# ------------------------------------------------------------
# 8.7 News management
# ------------------------------------------------------------

def test_8_7_news_management(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    open_management_section(
        driver,
        section_name="News",
        link_text="Manage News",
        expected_path="/news/"
    )


# ------------------------------------------------------------
# 8.8 Recognition management
# ------------------------------------------------------------

def test_8_8_recognition_management(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    open_management_section(
        driver,
        section_name="Recognition",
        link_text="Manage Recognition",
        expected_path="/recognition/"
    )


# ------------------------------------------------------------
# 8.9 Activities management
# ------------------------------------------------------------

def test_8_9_activities_management(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    open_management_section(
        driver,
        section_name="Activities",
        link_text="Manage Activities",
        expected_path="/activities/"
    )


# ------------------------------------------------------------
# 8.10 Admin profile information
# ------------------------------------------------------------

def test_8_10_admin_profile_information(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    header_content = driver.find_element(
        By.CSS_SELECTOR,
        ".admin-page-header-content"
    )

    header_text = header_content.text

    assert "Welcome back," in header_text

    assert (
        "Manage your website content from this control panel."
        in header_text
    )

    greeting = header_text.split(
        "Welcome back,",
        1
    )[1]

    displayed_name = greeting.split(
        ".",
        1
    )[0].strip()

    assert displayed_name != ""

    print(
        "\nTest 8.10 PASSED: Admin profile information verified."
    )


# ------------------------------------------------------------
# 8.11 Admin logout
# ------------------------------------------------------------

def test_8_11_admin_logout(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    assert is_dashboard_page(driver)

    logout_admin(driver)

    assert is_login_page(driver)

    # Verify dashboard access is blocked after logout.
    driver.get(DASHBOARD_URL)

    WebDriverWait(
        driver,
        WAIT_TIME
    ).until(
        lambda browser: is_login_page(browser)
    )

    assert is_login_page(driver)

    assert not is_dashboard_page(driver)

    print(
        "\nTest 8.11 PASSED: Admin logout verified."
    )


# ------------------------------------------------------------
# 8.12 Responsive dashboard
# ------------------------------------------------------------

def test_8_12_responsive_dashboard(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    # Save original browser size.
    original_size = driver.get_window_size()

    try:

        # Set mobile viewport.
        driver.set_window_size(
            390,
            844
        )

        wait = WebDriverWait(
            driver,
            WAIT_TIME
        )

        wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".admin-stat-grid")
            )
        )

        # Verify dashboard sections.
        selectors = [
            ".admin-page-header",
            ".admin-stat-grid",
            ".admin-management-grid",
            ".admin-quick-actions",
        ]

        for selector in selectors:

            element = driver.find_element(
                By.CSS_SELECTOR,
                selector
            )

            assert element.is_displayed(), (
                f"{selector} is not visible on mobile."
            )

        # Verify statistics use one column.
        stat_columns = driver.execute_script(
            """
            return getComputedStyle(
                document.querySelector('.admin-stat-grid')
            ).gridTemplateColumns;
            """
        )

        assert len(stat_columns.split()) == 1, (
            f"Statistics grid is not one column: {stat_columns}"
        )

        # Verify quick actions use one column.
        quick_columns = driver.execute_script(
            """
            return getComputedStyle(
                document.querySelector('.admin-quick-actions')
            ).gridTemplateColumns;
            """
        )

        assert len(quick_columns.split()) == 1, (
            f"Quick actions grid is not one column: {quick_columns}"
        )

        # Check horizontal overflow.
        page_width = driver.execute_script(
            "return document.documentElement.scrollWidth;"
        )

        viewport_width = driver.execute_script(
            "return document.documentElement.clientWidth;"
        )

        assert page_width <= viewport_width, (
            "Dashboard has horizontal overflow on mobile."
        )

        print(
            "\nTest 8.12 PASSED: Responsive dashboard verified."
        )

    finally:

        # Restore original browser size.
        driver.set_window_size(
            original_size["width"],
            original_size["height"]
        )


# ------------------------------------------------------------
# 8.13 Invalid admin URL
# ------------------------------------------------------------

def test_8_13_invalid_admin_url(
    driver,
    admin_credentials
):

    login_as_admin(
        driver,
        admin_credentials
    )

    wait_for_dashboard(driver)

    invalid_url = (
        f"{ADMIN_URL}invalid-dashboard-page/"
    )

    driver.get(invalid_url)

    wait = WebDriverWait(
        driver,
        WAIT_TIME
    )

    wait.until(
        lambda browser: (
            "404" in browser.title.lower()
            or "page not found" in browser.page_source.lower()
            or "not found" in browser.page_source.lower()
        )
    )

    page_content = driver.page_source.lower()

    assert (
        "404" in page_content
        or "page not found" in page_content
        or "not found" in page_content
    )

    print(
        "\nTest 8.13 PASSED: Invalid admin URL handled."
    )


# ------------------------------------------------------------
# 8.14 Unauthorized dashboard access
# ------------------------------------------------------------

def test_8_14_unauthorized_dashboard_access(
    driver
):

    protected_urls = [
        DASHBOARD_URL,
        f"{ADMIN_URL}jobs/",
        f"{ADMIN_URL}applications/",
        f"{ADMIN_URL}news/",
        f"{ADMIN_URL}recognition/",
        f"{ADMIN_URL}activities/",
    ]

    wait = WebDriverWait(
        driver,
        WAIT_TIME
    )

    # No login is performed in this test.
    for protected_url in protected_urls:

        driver.get(protected_url)

        wait.until(
            lambda browser: is_login_page(browser)
        )

        current_path = urlparse(
            driver.current_url
        ).path

        assert current_path.endswith(
            "/admin_login/"
        ), (
            f"Unauthorized access was not blocked: {protected_url}"
        )

        assert not is_dashboard_page(driver)

    print(
        "\nTest 8.14 PASSED: Unauthorized dashboard access blocked."
    )
