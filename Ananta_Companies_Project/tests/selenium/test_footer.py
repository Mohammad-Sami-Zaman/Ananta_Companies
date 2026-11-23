import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
    TimeoutException,
)


BASE_URL = "http://192.168.18.103:8000"
WAIT_TIME = 15

FOOTER_SELECTOR = "footer.ananta-footer"
NO_FOOTER_MARKER = "#page-content .no-footer-page"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def open_page(driver, path):
    """Open a page directly and wait for its main content."""

    driver.get(f"{BASE_URL}{path}")

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located((By.ID, "page-content"))
    )

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.find_element(By.ID, "page-content").text.strip()
    )


def get_footers(driver):
    """Return all matching footer elements currently in the DOM."""

    return driver.find_elements(By.CSS_SELECTOR, FOOTER_SELECTOR)


def get_footer(driver):
    """Wait for and return the website footer."""

    return WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, FOOTER_SELECTOR)
        )
    )


def wait_for_current_path(driver, expected_path):
    """
    Wait until AJAX navigation stores the expected path
    in sessionStorage and the new page content is available.
    """

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return sessionStorage.getItem('anantaCurrentPage');"
        ) == expected_path
    )

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: bool(
            d.find_element(By.ID, "page-content").text.strip()
        )
    )


def is_footer_visible(driver, footer):
    """
    Check actual footer visibility using Selenium and computed CSS.
    """

    try:
        if not footer.is_displayed():
            return False

        css_state = driver.execute_script(
            """
            const footer = arguments[0];
            const style = window.getComputedStyle(footer);

            return {
                display: style.display,
                visibility: style.visibility,
                opacity: style.opacity,
                width: footer.getBoundingClientRect().width,
                height: footer.getBoundingClientRect().height
            };
            """,
            footer
        )

        return (
            css_state["display"] != "none"
            and css_state["visibility"] not in ("hidden", "collapse")
            and float(css_state["opacity"]) > 0
            and css_state["width"] > 0
            and css_state["height"] > 0
        )

    except StaleElementReferenceException:
        return False


def wait_for_footer_visibility(driver, expected_visible):
    """
    Wait for the expected footer state.

    If the footer is expected to be hidden, it is acceptable for
    it either to be absent from the DOM or present but hidden.
    """

    def check_footer_state(d):
        try:
            footers = d.find_elements(
                By.CSS_SELECTOR,
                FOOTER_SELECTOR
            )

            # More than one footer is a separate duplication problem.
            if len(footers) > 1:
                return False

            # No footer in the DOM means it is not visible.
            if not footers:
                return expected_visible is False

            actual_visible = is_footer_visible(d, footers[0])

            return actual_visible == expected_visible

        except StaleElementReferenceException:
            return False

    try:
        WebDriverWait(driver, WAIT_TIME).until(
            check_footer_state
        )

    except TimeoutException:
        footers = driver.find_elements(
            By.CSS_SELECTOR,
            FOOTER_SELECTOR
        )

        diagnostic = []

        for footer in footers:
            try:
                diagnostic.append(
                    driver.execute_script(
                        """
                        const footer = arguments[0];
                        const style = window.getComputedStyle(footer);

                        return {
                            display: style.display,
                            visibility: style.visibility,
                            opacity: style.opacity,
                            inlineDisplay: footer.style.display,
                            className: footer.className,
                            width: footer.getBoundingClientRect().width,
                            height: footer.getBoundingClientRect().height
                        };
                        """,
                        footer
                    )
                )
            except StaleElementReferenceException:
                diagnostic.append("Footer became stale during inspection.")

        raise AssertionError(
            f"Footer visibility did not become {expected_visible}. "
            f"Number of footer elements: {len(footers)}. "
            f"CSS diagnostic: {diagnostic}"
        )


def wait_for_no_footer_marker(driver):
    """Wait until the Contact page's no-footer marker is present."""

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, NO_FOOTER_MARKER)
        )
    )


def diagnose_contact_footer(driver):
    """
    Inspect the Contact page marker and footer state.

    The footer may either be absent or present but hidden.
    """

    diagnostic = driver.execute_script(
        """
        const marker = document.querySelector(
            "#page-content .no-footer-page"
        );

        const footers = document.querySelectorAll(
            "footer.ananta-footer"
        );

        return {
            markerFound: Boolean(marker),
            footerCount: footers.length,
            footerStates: Array.from(footers).map(footer => {
                const style = window.getComputedStyle(footer);

                return {
                    display: style.display,
                    visibility: style.visibility,
                    opacity: style.opacity,
                    inlineDisplay: footer.style.display,
                    className: footer.className
                };
            })
        };
        """
    )

    print("\nContact page footer diagnostic:")
    print(diagnostic)

    return diagnostic


def inspect_footer_link(driver, link_text):
    """
    Locate a footer link, scroll it into view and inspect its
    center click point before clicking.
    """

    footer = get_footer(driver)

    link = footer.find_element(
        By.XPATH,
        f".//a[normalize-space(.)='{link_text}']"
    )

    driver.execute_script(
        """
        arguments[0].scrollIntoView({
            behavior: 'instant',
            block: 'center',
            inline: 'center'
        });
        """,
        link
    )

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: link.is_displayed() and link.is_enabled()
    )

    diagnostic = driver.execute_script(
        """
        const link = arguments[0];
        const rect = link.getBoundingClientRect();

        const x = rect.left + rect.width / 2;
        const y = rect.top + rect.height / 2;

        const hit = document.elementFromPoint(x, y);

        return {
            linkText: link.innerText,
            linkHref: link.href,
            elementAtClickPoint: hit
                ? hit.outerHTML.substring(0, 500)
                : null,
            clickPointInsideLink: hit
                ? link.contains(hit)
                : false
        };
        """,
        link
    )

    print(
        f"\nFooter link diagnostic for '{link_text}': "
        f"{diagnostic}"
    )

    return link


def click_footer_link(driver, link_text):
    """
    Click a footer link using normal Selenium interaction.

    JavaScript is used only for scrolling and diagnostics,
    not to trigger the link.
    """

    inspect_footer_link(driver, link_text)

    footer = get_footer(driver)

    link = footer.find_element(
        By.XPATH,
        f".//a[normalize-space(.)='{link_text}']"
    )

    try:
        driver.execute_script(
            """
            arguments[0].scrollIntoView({
                behavior: 'instant',
                block: 'center',
                inline: 'center'
            });
            """,
            link
        )

        WebDriverWait(driver, WAIT_TIME).until(
            EC.element_to_be_clickable(link)
        )

        # First attempt: normal Selenium click.
        try:
            link.click()

        except ElementClickInterceptedException:
            # Re-locate and scroll again before one normal
            # user-style ActionChains click attempt.
            footer = get_footer(driver)

            link = footer.find_element(
                By.XPATH,
                f".//a[normalize-space(.)='{link_text}']"
            )

            driver.execute_script(
                """
                arguments[0].scrollIntoView({
                    behavior: 'instant',
                    block: 'center',
                    inline: 'center'
                });
                """,
                link
            )

            WebDriverWait(driver, WAIT_TIME).until(
                EC.element_to_be_clickable(link)
            )

            ActionChains(driver).move_to_element(link).click().perform()

    except (
        ElementClickInterceptedException,
        TimeoutException,
        StaleElementReferenceException
    ) as exc:

        current_footers = driver.find_elements(
            By.CSS_SELECTOR,
            FOOTER_SELECTOR
        )

        diagnostic = driver.execute_script(
            """
            const link = arguments[0];

            if (!link || !link.isConnected) {
                return {
                    linkConnected: false,
                    message: "The link is no longer attached to the DOM."
                };
            }

            const rect = link.getBoundingClientRect();

            const x = rect.left + rect.width / 2;
            const y = rect.top + rect.height / 2;

            const hit = document.elementFromPoint(x, y);

            return {
                linkConnected: true,
                link: link.outerHTML,
                elementAtClickPoint: hit
                    ? hit.outerHTML.substring(0, 700)
                    : null,
                pointInsideLink: hit
                    ? link.contains(hit)
                    : false
            };
            """,
            link
        ) if link else {}

        pytest.fail(
            f"Could not click footer link '{link_text}'. "
            f"Footer count: {len(current_footers)}. "
            f"Diagnostic: {diagnostic}. "
            f"Original error: {exc}"
        )


# ============================================================
# 5.1 — FOOTER VISIBILITY
# ============================================================

@pytest.mark.parametrize(
    "path, expected_visible",
    [
        ("/", True),
        ("/about/", True),
        ("/sub-business/", True),
        ("/ananta_garments/", True),
        ("/ananta_sportswear/", True),
        ("/ananta_jeanswear/", True),
        ("/abm_fashions/", True),
        ("/paradise_washing/", True),
        ("/ananta_overseas/", True),
        ("/news/", True),
        ("/recognition/", True),
        ("/clients/", True),
        ("/activities/", True),
        ("/csr/", True),
        ("/jobs/", True),
        ("/contact/", False),
    ]
)
def test_5_1_footer_visibility(driver, path, expected_visible):

    open_page(driver, path)

    if path == "/contact/":
        wait_for_no_footer_marker(driver)
        diagnose_contact_footer(driver)

    wait_for_footer_visibility(
        driver,
        expected_visible
    )

    footers = get_footers(driver)

    assert len(footers) <= 1, (
        f"Expected at most one footer on {path}, "
        f"but found {len(footers)}."
    )

    if expected_visible:
        assert len(footers) == 1, (
            f"Footer is missing from {path}."
        )

        assert is_footer_visible(driver, footers[0]), (
            f"Footer exists but is not visible on {path}."
        )

    else:
        assert not footers or not is_footer_visible(
            driver,
            footers[0]
        ), (
            f"Footer should not be visible on {path}."
        )

    print(
        f"5.1 Footer visibility verified on {path}: "
        f"visible={expected_visible}"
    )


# ============================================================
# 5.2 — FOOTER CONTENT
# ============================================================

def test_5_2_footer_content(driver):

    open_page(driver, "/")

    footer = get_footer(driver)

    footer_text = footer.text.lower()

    expected_content = [
        "building lasting partnerships",
        "quality",
        "innovation",
        "excellence in apparel manufacturing",
        "explore ananta",
        "bangladesh offices",
        "dhaka",
        "uttara",
        "chittagong",
        "usa office",
        "ananta overseas",
        "bimpex limited inc.",
        "richardson",
    ]

    for expected_text in expected_content:

        assert expected_text in footer_text, (
            f"Expected footer content was not found: "
            f"{expected_text}"
        )

    print("5.2 Footer company and office information verified.")


# ============================================================
# 5.3 — FOOTER NAVIGATION
# ============================================================

@pytest.mark.parametrize(
    "link_text, expected_path",
    [
        ("Home", "/"),
        ("About Us", "/about/"),
        ("Our Clients", "/clients/"),
        ("Recognition", "/recognition/"),
        ("Our Activities", "/activities/"),
        ("Career Opportunities", "/jobs/"),
        ("Contact Us", "/contact/"),
    ]
)
def test_5_3_footer_navigation(
    driver,
    link_text,
    expected_path
):

    open_page(driver, "/news/")

    click_footer_link(driver, link_text)

    wait_for_current_path(
        driver,
        expected_path
    )

    assert driver.find_element(
        By.ID,
        "page-content"
    ).text.strip(), (
        f"Page content is empty after clicking {link_text}."
    )

    print(
        f"5.3 Footer navigation successful: "
        f"{link_text} -> {expected_path}"
    )


# ============================================================
# 5.4 — EMAIL LINKS
# ============================================================

def test_5_4_footer_email_links(driver):

    open_page(driver, "/")

    footer = get_footer(driver)

    email_links = footer.find_elements(
        By.CSS_SELECTOR,
        "a[href^='mailto:']"
    )

    assert email_links, (
        "No email link was found in the footer."
    )

    expected_email = "mailto:amin@bimpex.com"

    matching_links = [
        link for link in email_links
        if link.get_attribute("href") == expected_email
    ]

    assert matching_links, (
        f"Expected email destination was not found: "
        f"{expected_email}"
    )

    print(
        "5.4 Footer email link verified:",
        expected_email
    )


# ============================================================
# 5.5 — EXTERNAL LINKS
# ============================================================

def test_5_5_footer_external_links(driver):

    open_page(driver, "/")

    footer = get_footer(driver)

    external_links = footer.find_elements(
        By.CSS_SELECTOR,
        "a[href^='https://']"
    )

    assert external_links, (
        "No HTTPS external links were found in the footer."
    )

    expected_url = (
        "https://www.facebook.com/AnantaGroupOfCompanies"
    )

    matching_links = [
        link for link in external_links
        if link.get_attribute("href") == expected_url
    ]

    assert matching_links, (
        f"Expected external destination was not found: "
        f"{expected_url}"
    )

    for link in matching_links:

        assert link.get_attribute("target") == "_blank", (
            "External link does not open in a new tab."
        )

        rel_value = (
            link.get_attribute("rel") or ""
        ).lower().split()

        assert "noopener" in rel_value, (
            "External link is missing the noopener attribute."
        )

        assert "noreferrer" in rel_value, (
            "External link is missing the noreferrer attribute."
        )

    print(
        "5.5 Footer external link verified:",
        expected_url
    )


# ============================================================
# 5.6 — SOCIAL MEDIA LINKS
# ============================================================

def test_5_6_footer_social_media(driver):

    open_page(driver, "/")

    footer = get_footer(driver)

    social_links = footer.find_elements(
        By.CSS_SELECTOR,
        "a.ananta-footer-social"
    )

    assert social_links, (
        "No footer social media link was found."
    )

    expected_url = (
        "https://www.facebook.com/AnantaGroupOfCompanies"
    )

    for link in social_links:

        assert link.get_attribute("href") == expected_url, (
            "Footer social media link points to an unexpected URL."
        )

        assert "facebook" in link.text.lower(), (
            "Social media link does not contain Facebook text."
        )

    print(
        "5.6 Footer Facebook link verified:",
        expected_url
    )


# ============================================================
# 5.7 — FOOTER DUPLICATION AFTER AJAX NAVIGATION
# ============================================================

def test_5_7_footer_not_duplicated_after_ajax(driver):

    open_page(driver, "/news/")

    footers = get_footers(driver)

    assert len(footers) == 1, (
        f"Expected one footer initially, "
        f"found {len(footers)}."
    )

    assert is_footer_visible(driver, footers[0]), (
        "The initial footer is not visible."
    )

    navigation_steps = [
        ("About Us", "/about/"),
        ("Recognition", "/recognition/"),
        ("Our Clients", "/clients/"),
    ]

    for link_text, expected_path in navigation_steps:

        click_footer_link(driver, link_text)

        wait_for_current_path(
            driver,
            expected_path
        )

        footers = get_footers(driver)

        assert len(footers) == 1, (
            f"Footer duplication or removal detected after "
            f"navigating to {expected_path}. "
            f"Expected one footer, found {len(footers)}."
        )

        assert is_footer_visible(driver, footers[0]), (
            f"Footer is not visible after navigating "
            f"to {expected_path}."
        )

        print(
            f"5.7 Exactly one visible footer found after "
            f"AJAX navigation to {expected_path}."
        )


# ============================================================
# 5.8 — PAGE-SPECIFIC FOOTER BEHAVIOUR
# ============================================================

def test_5_8_contact_page_hides_footer_on_direct_load(driver):

    open_page(driver, "/contact/")

    wait_for_no_footer_marker(driver)

    diagnostic = diagnose_contact_footer(driver)

    assert diagnostic["markerFound"], (
        "The Contact page does not contain the "
        ".no-footer-page marker."
    )

    wait_for_footer_visibility(
        driver,
        False
    )

    footers = get_footers(driver)

    assert (
        len(footers) == 0
        or not is_footer_visible(driver, footers[0])
    ), (
        "Footer should be absent or hidden on the "
        "Contact page."
    )

    print(
        "5.8 Footer correctly absent or hidden "
        "on direct Contact page load."
    )


def test_5_8_contact_page_hides_footer_after_ajax(driver):

    open_page(driver, "/news/")

    # Confirm that the footer is visible before navigation.
    initial_footers = get_footers(driver)

    assert len(initial_footers) == 1, (
        "Expected exactly one footer before navigating "
        "to the Contact page."
    )

    assert is_footer_visible(driver, initial_footers[0]), (
        "Footer is not visible before Contact page navigation."
    )

    click_footer_link(
        driver,
        "Contact Us"
    )

    wait_for_current_path(
        driver,
        "/contact/"
    )

    wait_for_no_footer_marker(driver)

    diagnostic = diagnose_contact_footer(driver)

    assert diagnostic["markerFound"], (
        "The Contact page marker was not found after AJAX navigation."
    )

    wait_for_footer_visibility(
        driver,
        False
    )

    footers = get_footers(driver)

    assert (
        len(footers) == 0
        or not is_footer_visible(driver, footers[0])
    ), (
        "Footer should be absent or hidden after AJAX navigation "
        "to the Contact page."
    )

    print(
        "5.8 Footer correctly absent or hidden after "
        "AJAX navigation to Contact."
    )