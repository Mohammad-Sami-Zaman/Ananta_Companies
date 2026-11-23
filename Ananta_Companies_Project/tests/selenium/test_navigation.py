import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = "http://192.168.18.103:8000"
WAIT_TIME = 15

# Public URLs taken from your Ananta_app/urls.py.
PUBLIC_PAGES = [
    "/",
    "/about/",
    "/recognition/",
    "/clients/",
    "/jeans/",
    "/shorts/",
    "/kids/",
    "/directors/",
    "/activities/",
    "/csr/",
    "/machines/",
    "/sub-business/",
    "/environment/",
    "/social/",
    "/safety/",
    "/glance/",
    "/news/",
    "/jobs/",
    "/contact/",
]


def open_homepage(driver):
    driver.get(BASE_URL)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".home-navbar")
        )
    )

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )


def wait_for_page_path(driver, path):
    """Wait until the AJAX navigation code records the requested page."""
    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return sessionStorage.getItem('anantaCurrentPage')"
        ) == path
    )

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "#page-content")
        )
    )


def find_nav_link(driver, link_text):
    """Find a navbar link by its visible text."""
    return driver.find_element(
        By.XPATH,
        (
            "//nav[contains(@class, 'home-navbar')]"
            f"//a[normalize-space(.)='{link_text}']"
        )
    )


def open_dropdown(driver, dropdown_name):
    """
    Open a navbar dropdown.

    Your navbar uses hover on desktop and click on mobile/tablet.
    This helper uses the mobile click behavior to test it consistently.
    """
    driver.set_window_size(900, 900)

    button = driver.find_element(
        By.XPATH,
        (
            "//nav[contains(@class, 'home-navbar')]"
            "//button[contains(@class, 'home-nav-dropdown-link') "
            f"and contains(normalize-space(.), '{dropdown_name}')]"
        )
    )

    if button.get_attribute("aria-expanded") != "true":
        button.click()

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: button.get_attribute("aria-expanded") == "true"
    )

    return button


def click_dropdown_link(driver, dropdown_name, link_text, expected_path):
    open_dropdown(driver, dropdown_name)

    link = driver.find_element(
        By.XPATH,
        (
            "//nav[contains(@class, 'home-navbar')]"
            f"//div[contains(@class, 'home-dropdown-menu')]"
            f"//a[normalize-space(.)='{link_text}']"
        )
    )

    WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of(link)
    )

    link.click()
    wait_for_page_path(driver, expected_path)


# ============================================================
# 2.1 — NAVBAR VISIBILITY
# ============================================================

@pytest.mark.parametrize(
    "page",
    [
        "/",
        "/about/",
        "/jobs/",
        "/contact/",
    ]
)
def test_2_1_navbar_visibility(driver, page):
    driver.get(BASE_URL + page)

    navbar = WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".home-navbar")
        )
    )

    assert navbar.is_displayed()

    logo = navbar.find_element(
        By.CSS_SELECTOR,
        ".home-logo img"
    )

    assert logo.is_displayed()

    print("Navbar is visible on:", page)


# ============================================================
# 2.2 — LOGO NAVIGATION
# ============================================================

def test_2_2_logo_navigation(driver):
    driver.get(BASE_URL + "/about/")

    logo = WebDriverWait(driver, WAIT_TIME).until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, ".home-logo")
        )
    )

    logo.click()

    wait_for_page_path(driver, "/")

    assert driver.current_url.rstrip("/") == BASE_URL.rstrip("/")

    print("Clicking the logo returned to the homepage.")


# ============================================================
# 2.3 — HOME NAVIGATION
# ============================================================

def test_2_3_home_navigation(driver):
    driver.get(BASE_URL + "/about/")

    home_link = WebDriverWait(driver, WAIT_TIME).until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//nav[contains(@class, 'home-navbar')]"
                "//a[normalize-space(.)='Home']"
            )
        )
    )

    home_link.click()

    wait_for_page_path(driver, "/")

    assert driver.current_url.rstrip("/") == BASE_URL.rstrip("/")

    print("Home navbar link opened the homepage.")


# ============================================================
# 2.4 — ABOUT NAVIGATION
# ============================================================

def test_2_4_about_navigation(driver):
    open_homepage(driver)

    click_dropdown_link(
        driver,
        "About",
        "Company Overview",
        "/about/"
    )

    assert driver.find_element(
        By.CSS_SELECTOR,
        ".home-navbar"
    ).is_displayed()

    print("About page loaded through the navbar.")


# ============================================================
# 2.5 — BUSINESS NAVIGATION
# ============================================================

def test_2_5_business_navigation(driver):
    open_homepage(driver)

    # Your navbar does not have a separate Business link.
    # Sub Business is located inside the About dropdown.
    click_dropdown_link(
        driver,
        "About",
        "Sub Business",
        "/sub-business/"
    )

    print("Sub Business page loaded through the About dropdown.")


# ============================================================
# 2.6 — CAREER NAVIGATION
# ============================================================

def test_2_6_career_navigation(driver):
    open_homepage(driver)

    careers_link = find_nav_link(driver, "Careers")
    careers_link.click()

    wait_for_page_path(driver, "/jobs/")

    print("Careers page loaded successfully.")


# ============================================================
# 2.7 — CONTACT NAVIGATION
# ============================================================

def test_2_7_contact_navigation(driver):
    open_homepage(driver)

    contact_link = find_nav_link(driver, "Contact")
    contact_link.click()

    wait_for_page_path(driver, "/contact/")

    print("Contact page loaded successfully.")


# ============================================================
# 2.8 — DROPDOWN OPEN AND CLOSE
# ============================================================

def test_2_8_dropdown_open_and_close(driver):
    open_homepage(driver)

    # Use a mobile/tablet viewport because your JavaScript
    # opens dropdowns by click when width <= 991px.
    driver.set_window_size(900, 900)

    dropdown_button = driver.find_element(
        By.XPATH,
        (
            "//nav[contains(@class, 'home-navbar')]"
            "//button[contains(@class, 'home-nav-dropdown-link') "
            "and contains(normalize-space(.), 'About')]"
        )
    )

    assert dropdown_button.get_attribute("aria-expanded") == "false"

    # Open dropdown.
    dropdown_button.click()

    assert dropdown_button.get_attribute("aria-expanded") == "true"

    dropdown = driver.find_element(
        By.ID,
        "about-dropdown"
    )

    assert dropdown.is_displayed()

    print("About dropdown opened successfully.")

    # Press Escape to close dropdown.
    driver.find_element(By.TAG_NAME, "body").send_keys("\u001b")

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: dropdown_button.get_attribute("aria-expanded") == "false"
    )

    print("About dropdown closed successfully.")


# ============================================================
# 2.9 — DROPDOWN LINKS
# ============================================================

def test_2_9_about_dropdown_links(driver):
    open_homepage(driver)

    about_links = [
        ("Company Overview", "/about/"),
        ("Board of Directors", "/directors/"),
        ("Activities", "/activities/"),
        ("CSR", "/csr/"),
        ("Sub Business", "/sub-business/"),
        ("Machines & Equipments", "/machines/"),
        ("News", "/news/"),
        ("Bangladesh at a glance", "/glance/"),
    ]

    for link_text, expected_path in about_links:
        click_dropdown_link(
            driver,
            "About",
            link_text,
            expected_path
        )

        assert driver.find_element(
            By.CSS_SELECTOR,
            ".home-navbar"
        ).is_displayed()

        print(
            "About dropdown link worked:",
            link_text,
            "->",
            expected_path
        )


def test_2_9_products_dropdown_links(driver):
    open_homepage(driver)

    product_links = [
        ("Long Pants", "/jeans/"),
        ("Shorts", "/shorts/"),
        ("Kids Wear", "/kids/"),
    ]

    for link_text, expected_path in product_links:
        click_dropdown_link(
            driver,
            "Products",
            link_text,
            expected_path
        )

        print(
            "Products dropdown link worked:",
            link_text,
            "->",
            expected_path
        )


def test_2_9_compliance_dropdown_links(driver):
    open_homepage(driver)

    compliance_links = [
        ("Environment", "/environment/"),
        ("Social", "/social/"),
        ("Safety", "/safety/"),
    ]

    for link_text, expected_path in compliance_links:
        click_dropdown_link(
            driver,
            "Compliance",
            link_text,
            expected_path
        )

        print(
            "Compliance dropdown link worked:",
            link_text,
            "->",
            expected_path
        )


# ============================================================
# 2.10 — AJAX NAVIGATION
# ============================================================

def test_2_10_ajax_navigation(driver):
    open_homepage(driver)

    original_url = driver.current_url

    # Store the current document's performance navigation count.
    original_navigation_count = driver.execute_script(
        "return performance.getEntriesByType('navigation').length"
    )

    careers_link = find_nav_link(driver, "Careers")
    careers_link.click()

    wait_for_page_path(driver, "/jobs/")

    # AJAX navigation should keep the address bar at "/".
    assert driver.current_url.rstrip("/") == BASE_URL.rstrip("/")

    # The page should still be the same browser document.
    new_navigation_count = driver.execute_script(
        "return performance.getEntriesByType('navigation').length"
    )

    assert new_navigation_count == original_navigation_count

    assert driver.execute_script(
        "return sessionStorage.getItem('anantaCurrentPage')"
    ) == "/jobs/"

    print("AJAX navigation changed page content without a full-page reload.")
    print("Address bar:", driver.current_url)


# ============================================================
# 2.11 — URL BEHAVIOR
# ============================================================

def test_2_11_url_behavior_during_ajax_navigation(driver):
    open_homepage(driver)

    careers_link = find_nav_link(driver, "Careers")
    careers_link.click()

    wait_for_page_path(driver, "/jobs/")

    assert driver.current_url.rstrip("/") == BASE_URL.rstrip("/")
    assert driver.execute_script(
        "return sessionStorage.getItem('anantaCurrentPage')"
    ) == "/jobs/"

    print("Visible URL remains / while the stored page path is /jobs/.")


# ============================================================
# 2.12 — BROWSER BACK
# ============================================================

def test_2_12_browser_back(driver):
    open_homepage(driver)

    about_button = find_nav_link(driver, "Recognition")
    about_button.click()

    wait_for_page_path(driver, "/recognition/")

    careers_link = find_nav_link(driver, "Careers")
    careers_link.click()

    wait_for_page_path(driver, "/jobs/")

    driver.back()

    wait_for_page_path(driver, "/recognition/")

    assert driver.current_url.rstrip("/") == BASE_URL.rstrip("/")

    print("Browser Back returned to the previous AJAX page.")


# ============================================================
# 2.13 — BROWSER FORWARD
# ============================================================

def test_2_13_browser_forward(driver):
    open_homepage(driver)

    recognition_link = find_nav_link(driver, "Recognition")
    recognition_link.click()

    wait_for_page_path(driver, "/recognition/")

    careers_link = find_nav_link(driver, "Careers")
    careers_link.click()

    wait_for_page_path(driver, "/jobs/")

    driver.back()
    wait_for_page_path(driver, "/recognition/")

    driver.forward()
    wait_for_page_path(driver, "/jobs/")

    assert driver.current_url.rstrip("/") == BASE_URL.rstrip("/")

    print("Browser Forward returned to the next AJAX page.")


# ============================================================
# 2.14 — DIRECT PAGE ACCESS
# ============================================================

@pytest.mark.parametrize("page", PUBLIC_PAGES)
def test_2_14_direct_page_access(driver, page):
    driver.get(BASE_URL + page)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "#page-content")
        )
    )

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    assert driver.find_element(
        By.CSS_SELECTOR,
        ".home-navbar"
    ).is_displayed()

    assert driver.find_element(
        By.CSS_SELECTOR,
        "#page-content"
    ).text.strip()

    print("Direct page access successful:", page)


# ============================================================
# 2.15 — PAGE REFRESH
# ============================================================

def test_2_15_page_refresh(driver):
    driver.get(BASE_URL + "/about/")

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return sessionStorage.getItem('anantaCurrentPage')"
        ) == "/about/"
    )

    driver.refresh()

    # Your base.html script restores the previously viewed page
    # after a refresh, even though the visible URL is "/".
    wait_for_page_path(driver, "/about/")

    assert driver.find_element(
        By.CSS_SELECTOR,
        ".home-navbar"
    ).is_displayed()

    assert driver.find_element(
        By.CSS_SELECTOR,
        "#page-content"
    ).text.strip()

    print("About page was restored successfully after refresh.")


# ============================================================
# 2.16 — INVALID URL
# ============================================================

def test_2_16_invalid_url(driver):
    invalid_url = BASE_URL + "/this-page-does-not-exist-for-testing/"

    driver.get(invalid_url)

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            """
            const nav = performance.getEntriesByType('navigation')[0];
            return nav && nav.responseStatus > 0;
            """
        )
    )

    response_status = driver.execute_script(
        """
        return performance.getEntriesByType('navigation')[0].responseStatus;
        """
    )

    page_text = driver.find_element(
        By.TAG_NAME,
        "body"
    ).text.strip()

    assert response_status == 404
    assert page_text

    print("Invalid URL returned HTTP status:", response_status)
    print("404 page contains a response body.")

    # This verifies the HTTP 404 response.
    # To verify the design/content of your custom 404 template,
    # we need its actual HTML or a unique selector from that template.


# ============================================================
# 2.17 — NAVBAR DUPLICATION
# ============================================================

def test_2_17_navbar_not_duplicated_after_ajax(driver):
    open_homepage(driver)

    for link_text, expected_path in [
        ("Recognition", "/recognition/"),
        ("Clients", "/clients/"),
        ("Careers", "/jobs/"),
        ("Contact", "/contact/"),
    ]:
        link = find_nav_link(driver, link_text)
        link.click()

        wait_for_page_path(driver, expected_path)

        navbar_count = driver.find_elements(
            By.CSS_SELECTOR,
            "nav.home-navbar"
        )

        assert len(navbar_count) == 1, (
            f"Expected one navbar after {expected_path}, "
            f"but found {len(navbar_count)}."
        )

        print(
            "Navbar count after",
            expected_path,
            ":",
            len(navbar_count)
        )


# ============================================================
# 2.18 — NAVIGATION AFTER REFRESH
# ============================================================

def test_2_18_navigation_after_refresh(driver):
    open_homepage(driver)

    driver.refresh()

    WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".home-navbar")
        )
    )

    careers_link = find_nav_link(driver, "Careers")
    careers_link.click()

    wait_for_page_path(driver, "/jobs/")

    assert driver.find_element(
        By.CSS_SELECTOR,
        ".home-navbar"
    ).is_displayed()

    print("Navbar navigation works after refreshing the homepage.")


# ============================================================
# 2.19 — ADMIN ROUTE ISOLATION
# ============================================================

def test_2_19_admin_route_isolation(driver):
    admin_login_url = (
        BASE_URL + "/control-ajan/any-routes/admin_login/"
    )

    driver.get(admin_login_url)

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    # Admin URLs are excluded from the AJAX navigation handler.
    # Therefore, the browser should retain the actual admin URL.
    assert "/control-ajan/any-routes/admin_login/" in driver.current_url

    assert driver.find_element(
        By.TAG_NAME,
        "body"
    ).text.strip()

    print("Admin login route opened through normal browser navigation.")
    print("Current URL:", driver.current_url)


# ============================================================
# 2.20 — NAVIGATION CONSISTENCY
# ============================================================

def test_2_20_navigation_consistency(driver):
    open_homepage(driver)

    navigation_steps = [
        ("Recognition", "/recognition/"),
        ("Clients", "/clients/"),
        ("Careers", "/jobs/"),
        ("Contact", "/contact/"),
    ]

    for link_text, expected_path in navigation_steps:
        link = find_nav_link(driver, link_text)
        link.click()

        wait_for_page_path(driver, expected_path)

        # Navbar should remain available after each AJAX page change.
        navbar = driver.find_element(
            By.CSS_SELECTOR,
            ".home-navbar"
        )

        assert navbar.is_displayed()

        # The navbar should not be inserted into #page-content.
        navbar_inside_content = driver.find_elements(
            By.CSS_SELECTOR,
            "#page-content nav.home-navbar"
        )

        assert len(navbar_inside_content) == 0

        print(
            "Navigation is consistent:",
            link_text,
            "->",
            expected_path
        )