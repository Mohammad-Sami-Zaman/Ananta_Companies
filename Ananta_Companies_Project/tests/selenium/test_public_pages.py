# ============================================================
# CATEGORY 3 — PUBLIC PAGE TESTING
# File: tests/selenium/test_public_pages.py
# ============================================================

import urllib.error
import urllib.request

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"
WAIT_SECONDS = 15


# ============================================================
# COMMON HELPER FUNCTIONS
# ============================================================

def open_page(driver, path):
    """
    Open a page directly and wait until the browser finishes loading.
    """

    url = f"{BASE_URL}{path}"

    driver.get(url)

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )


def page_text(driver):
    """
    Return all visible page text in lowercase.
    """

    return driver.find_element(
        By.TAG_NAME,
        "body"
    ).text.lower()


def get_dom_text(element):
    """
    Return text stored inside an HTML element.

    This is useful when Selenium's .text returns an empty
    string because of CSS visibility or animation.
    """

    return (
        element.get_attribute("textContent") or ""
    ).strip()


def assert_heading_exists(driver, selector):
    """
    Verify that an expected section or heading exists.
    """

    element = WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, selector)
        )
    )

    assert element is not None, (
        f"Expected element was not found: {selector}"
    )

    return element


def click_after_scroll(driver, element):
    """
    Scroll an element into the browser viewport and click it
    using Selenium's normal click operation.
    """

    driver.execute_script(
        """
        document.documentElement.style.scrollBehavior = 'auto';

        arguments[0].scrollIntoView({
            block: 'center',
            inline: 'nearest',
            behavior: 'instant'
        });
        """,
        element
    )

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: element.is_displayed() and element.is_enabled()
    )

    element.click()


# ============================================================
# 3.1 — ABOUT PAGE
# ============================================================

def test_3_1_about_page_content_and_layout(driver):

    open_page(driver, "/about/")

    # Verify important sections.
    assert_heading_exists(driver, "#about-hero-title")
    assert_heading_exists(driver, "#about-overview")
    assert_heading_exists(driver, "#about-capabilities")
    assert_heading_exists(driver, "#about-facilities")
    assert_heading_exists(driver, "#about-products")
    assert_heading_exists(driver, "#about-locations")
    assert_heading_exists(driver, "#about-buyer-support")
    assert_heading_exists(driver, "#about-people")

    text = page_text(driver)

    # Verify displayed company information.
    assert "built on experience" in text
    assert "driven by excellence" in text
    assert "1992" in text
    assert "product development" in text
    assert "quality" in text

    # Verify gallery images.
    images = driver.find_elements(
        By.CSS_SELECTOR,
        ".about-gallery-item img"
    )

    assert len(images) > 0, (
        "No About gallery images were found."
    )

    for image in images:
        assert image.get_attribute("src"), (
            "An About gallery image has no source."
        )

    print("\n3.1 About page content and layout verified.")


# ============================================================
# 3.2 — COMPANY OVERVIEW
# ============================================================

def test_3_2_company_overview_information(driver):

    open_page(driver, "/about/")

    overview = assert_heading_exists(
        driver,
        ".about-overview-content"
    )

    overview_text = get_dom_text(overview).lower()

    assert overview_text, (
        "Company overview section is empty."
    )

    assert "1992" in overview_text, (
        "Company establishment year was not found."
    )

    assert (
        "ananta" in overview_text
        or "apparel" in overview_text
    ), "Company overview does not contain expected company information."

    print("\n3.2 Company overview information verified.")


# ============================================================
# 3.3 — BUSINESS CARDS AND NAVIGATION
# ============================================================


# ============================================================
# 3.3 — BUSINESS CARDS AND SAME-PAGE CONTENT NAVIGATION
# ============================================================

def test_3_3_business_cards_and_navigation(driver):

    open_page(driver, "/sub-business/")

    assert_heading_exists(driver, ".business-hero")
    assert_heading_exists(driver, ".business-introduction")
    assert_heading_exists(driver, ".business-units")

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        ".business-unit-card"
    )

    assert len(cards) == 6, (
        f"Expected 6 business cards, found {len(cards)}."
    )

    expected_companies = [
        "ananta garments",
        "ananta sportswear",
        "ananta jeanswear",
        "abm fashions",
        "paradise washing",
        "ananta overseas",
    ]

    for company in expected_companies:

        # Find the card belonging to the selected company.
        matching_cards = [
            card for card in driver.find_elements(
                By.CSS_SELECTOR,
                ".business-unit-card"
            )
            if company in get_dom_text(card).lower()
        ]

        assert matching_cards, (
            f"Business card not found: {company}"
        )

        card = matching_cards[0]

        # Find its Explore More interaction.
        explore_button = card.find_element(
            By.CSS_SELECTOR,
            "a.business-show-more"
        )

        assert explore_button.is_displayed(), (
            f"Explore More is not visible for {company}."
        )

        assert explore_button.is_enabled(), (
            f"Explore More is disabled for {company}."
        )

        # Check that the interaction has a destination.
        href = explore_button.get_attribute("href")

        assert href, (
            f"Explore More has no destination for {company}."
        )

        # Click the business card interaction.
        click_after_scroll(driver, explore_button)

        # Verify that the selected company's content is displayed.
        WebDriverWait(driver, WAIT_SECONDS).until(
            lambda d: company in page_text(d)
        )

        assert company in page_text(driver), (
            f"Details for {company} were not displayed."
        )

        print(
            f"Verified same-page business content: {company}"
        )

    print(
        "\n3.3 All six business cards and same-page "
        "content interactions verified."
    )



# ============================================================
# 3.4–3.9 — INDIVIDUAL BUSINESS DETAIL PAGES
# ============================================================

@pytest.mark.parametrize(
    "scenario, url, section_selector, expected_text",
    [
        (
            "3.4",
            "/ananta_garments/",
            ".garments-section",
            "ananta garments",
        ),
        (
            "3.5",
            "/ananta_sportswear/",
            ".garments-section",
            "ananta sportswear",
        ),
        (
            "3.6",
            "/ananta_jeanswear/",
            ".jeanswear-section",
            "ananta jeanswear",
        ),
        (
            "3.7",
            "/abm_fashions/",
            ".abm-section",
            "abm fashions",
        ),
        (
            "3.8",
            "/paradise_washing/",
            ".pwpl-section",
            "paradise washing",
        ),
        (
            "3.9",
            "/ananta_overseas/",
            ".overseas-section",
            "ananta overseas",
        ),
    ],
)

def test_3_4_to_3_9_company_detail_pages(
    driver,
    scenario,
    url,
    section_selector,
    expected_text
):

    open_page(driver, url)

    section = assert_heading_exists(
        driver,
        section_selector
    )

    section_text = get_dom_text(section).lower()

    assert section_text, (
        f"{scenario}: Company detail section is empty."
    )

    assert expected_text in section_text, (
        f"{scenario}: Expected company name "
        f"'{expected_text}' was not found."
    )

    # Verify images when present.
    images = section.find_elements(
        By.CSS_SELECTOR,
        "img"
    )

    for image in images:
        src = image.get_attribute("src")

        assert src, (
            f"{scenario}: A company image has no source."
        )

    print(f"\n{scenario} Company detail page verified: {url}")


# ============================================================
# 3.10 — CAREER PAGE AND JOB VACANCIES
# ============================================================

def test_3_10_career_page_and_job_vacancies(driver):

    open_page(driver, "/jobs/")

    assert_heading_exists(driver, ".jobs-hero")
    assert_heading_exists(driver, ".jobs-section")

    text = page_text(driver)

    assert "join our team" in text
    assert "find your opportunity" in text

    job_cards = driver.find_elements(
        By.CSS_SELECTOR,
        "article.job-card"
    )

    if not job_cards:

        assert "no current openings" in text, (
            "No job cards were found and the expected "
            "empty-state message is missing."
        )

        pytest.skip(
            "Career page loaded correctly, but no job vacancies "
            "are currently available to test."
        )

    for card in job_cards:

        title = card.find_element(
            By.CSS_SELECTOR,
            "h3"
        )

        assert get_dom_text(title), (
            "A job card has an empty job title."
        )

        details_link = card.find_element(
            By.CSS_SELECTOR,
            "a.job-button"
        )

        href = details_link.get_attribute("href")

        assert href, (
            "A job card has no View Details destination."
        )

        assert "/jobs/" in href, (
            f"Unexpected job details URL: {href}"
        )

        job_id = href.rstrip("/").split("/")[-1]

        assert job_id.isdigit(), (
            f"Expected a numeric job ID in URL: {href}"
        )

    print(
        f"\n3.10 Career page verified. "
        f"Job vacancies found: {len(job_cards)}"
    )


# ============================================================
# 3.10 — JOB DETAIL AND APPLICATION NAVIGATION
# ============================================================


def test_3_10_job_detail_and_application_navigation(driver):

    open_page(driver, "/jobs/")

    job_cards = driver.find_elements(
        By.CSS_SELECTOR,
        "article.job-card"
    )

    if not job_cards:
        pytest.skip(
            "No job vacancies are available for job-detail testing."
        )

    # Find the first job's View Details link.
    details_link = job_cards[0].find_element(
        By.CSS_SELECTOR,
        "a.job-button"
    )

    expected_url = details_link.get_attribute("href")

    assert expected_url, (
        "The View Details link has no destination."
    )

    # Extract the expected path from the absolute URL.
    expected_path = "/" + expected_url.split("/", 3)[-1]

    # Click the link using Selenium.
    click_after_scroll(driver, details_link)

    # Wait until the job detail content is loaded.
    WebDriverWait(driver, WAIT_SECONDS).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".job-detail-hero")
        )
    )

    # AJAX navigation keeps the browser URL at "/".
    # Therefore, check the actual page path stored in sessionStorage.
    actual_path = driver.execute_script(
        "return sessionStorage.getItem('anantaCurrentPage');"
    )

    assert actual_path is not None, (
        "The actual page path was not stored in sessionStorage."
    )

    assert actual_path.rstrip("/") == expected_path.rstrip("/"), (
        f"Incorrect job detail page. "
        f"Expected: {expected_path}, "
        f"Received: {actual_path}"
    )

    # Verify that the job title is displayed.
    job_title = driver.find_element(
        By.CSS_SELECTOR,
        ".job-detail-hero h1"
    )

    assert job_title.get_attribute("textContent").strip(), (
        "Job detail page has no job title."
    )

    # Verify that the Apply button exists and has a destination.
    apply_button = driver.find_element(
        By.CSS_SELECTOR,
        "a.apply-button"
    )

    apply_url = apply_button.get_attribute("href")

    assert apply_url, (
        "The Apply button has no destination."
    )

    print(
        "3.10 Job detail navigation verified."
    )
    print(f"Expected page path: {expected_path}")
    print(f"Actual stored page path: {actual_path}")
    print(f"Application destination: {apply_url}")



# ============================================================
# 3.11 — NEWS CARDS AND CONTENT
# ============================================================

def test_3_11_news_cards_and_content(driver):

    open_page(driver, "/news/")

    assert_heading_exists(driver, ".news-hero")
    assert_heading_exists(driver, ".news-section")

    text = page_text(driver)

    assert "news & updates" in text

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        "article.news-card"
    )

    if not cards:

        assert "no news available" in text, (
            "No news cards were found and the expected "
            "empty-state message is missing."
        )

        pytest.skip(
            "News page is available but contains no news records."
        )

    for card in cards:

        heading = card.find_element(
            By.CSS_SELECTOR,
            "h3"
        )

        assert get_dom_text(heading), (
            "A news card has an empty title."
        )

        # Check image or image placeholder.
        image_or_placeholder = card.find_elements(
            By.CSS_SELECTOR,
            ".news-image img, .news-image-placeholder"
        )

        assert image_or_placeholder, (
            "A news card has neither an image nor a placeholder."
        )

        images = card.find_elements(
            By.CSS_SELECTOR,
            ".news-image img"
        )

        for image in images:
            assert image.get_attribute("src"), (
                "A news image has no source."
            )

    print(
        f"\n3.11 News cards and content verified. "
        f"News records found: {len(cards)}"
    )


# ============================================================
# 3.11 — NEWS PAGINATION
# ============================================================

def test_3_11_news_pagination_when_needed(driver):

    open_page(driver, "/news/")

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        "article.news-card"
    )

    if len(cards) <= 4:
        pytest.skip(
            "News pagination requires more than 4 news records."
        )

    pager = WebDriverWait(driver, WAIT_SECONDS).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".machines-pagination")
        )
    )

    next_button = pager.find_element(
        By.CSS_SELECTOR,
        '[aria-label="Next page"]'
    )

    assert next_button.is_enabled(), (
        "Next page button is disabled on the first page."
    )

    # Capture pagination information before clicking.
    info_elements = driver.find_elements(
        By.CSS_SELECTOR,
        ".machines-page-info"
    )

    before_text = (
        get_dom_text(info_elements[0])
        if info_elements
        else ""
    )

    click_after_scroll(driver, next_button)

    # Wait for pagination information to change.
    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: (
            bool(
                d.find_elements(
                    By.CSS_SELECTOR,
                    ".machines-page-info"
                )
            )
            and get_dom_text(
                d.find_element(
                    By.CSS_SELECTOR,
                    ".machines-page-info"
                )
            ) != before_text
        )
    )

    after_text = get_dom_text(
        driver.find_element(
            By.CSS_SELECTOR,
            ".machines-page-info"
        )
    )

    assert after_text, (
        "Pagination information is empty after clicking Next."
    )

    assert after_text != before_text, (
        "News pagination did not change the displayed page."
    )

    print(
        "\n3.11 News pagination verified. "
        f"Before: {before_text} | After: {after_text}"
    )


# ============================================================
# 3.12 — RECOGNITION CONTENT
# ============================================================

def test_3_12_recognition_content(driver):

    open_page(driver, "/recognition/")

    assert_heading_exists(driver, ".recognition-hero")
    assert_heading_exists(driver, ".recognition-showcase")

    text = page_text(driver)

    assert "recognition" in text

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        ".recognition-row"
    )

    if not cards:

        assert "no recognition available" in text, (
            "No recognition records were found and the "
            "expected empty-state message is missing."
        )

        pytest.skip(
            "Recognition page is available but has no records."
        )

    for card in cards:

        heading = card.find_element(
            By.CSS_SELECTOR,
            "h2"
        )

        assert get_dom_text(heading), (
            "A recognition record has an empty title."
        )

        images = card.find_elements(
            By.CSS_SELECTOR,
            ".recognition-image"
        )

        placeholders = card.find_elements(
            By.CSS_SELECTOR,
            ".recognition-no-image"
        )

        assert images or placeholders, (
            "A recognition record has neither an image "
            "nor an image placeholder."
        )

        for image in images:
            assert image.get_attribute("src"), (
                "A recognition image has no source."
            )

    print(
        f"\n3.12 Recognition content verified. "
        f"Records found: {len(cards)}"
    )


# ============================================================
# 3.13 — CLIENTS CONTENT AND IMAGES
# ============================================================

def test_3_13_clients_content_and_images(driver):

    open_page(driver, "/clients/")

    assert_heading_exists(driver, ".clients-hero")
    assert_heading_exists(driver, ".clients-section")

    text = page_text(driver)

    assert "our trusted clients" in text
    assert "trusted by leading organizations" in text

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        ".client-card"
    )

    if not cards:

        assert "no clients available" in text, (
            "No client cards were found and the expected "
            "empty-state message is missing."
        )

        pytest.skip(
            "Clients page is available but contains no client records."
        )

    for card in cards:

        heading = card.find_element(
            By.CSS_SELECTOR,
            "h3"
        )

        assert get_dom_text(heading), (
            "A client card has an empty client name."
        )

        images = card.find_elements(
            By.CSS_SELECTOR,
            ".client-card-image img"
        )

        placeholders = card.find_elements(
            By.CSS_SELECTOR,
            ".client-no-image"
        )

        assert images or placeholders, (
            "A client card has neither an image "
            "nor a placeholder."
        )

        for image in images:
            assert image.get_attribute("src"), (
                "A client image has no source."
            )

    print(
        f"\n3.13 Clients content verified. "
        f"Client records found: {len(cards)}"
    )


# ============================================================
# 3.14 — ACTIVITIES CONTENT
# ============================================================

def test_3_14_activities_content(driver):

    open_page(driver, "/activities/")

    assert_heading_exists(driver, ".activities-hero")
    assert_heading_exists(driver, ".activities-showcase")

    text = page_text(driver)

    assert "activities" in text

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        ".activities-row"
    )

    if not cards:

        assert "no activities available" in text, (
            "No activity records were found and the expected "
            "empty-state message is missing."
        )

        pytest.skip(
            "Activities page is available but has no activity records."
        )

    for card in cards:

        heading = card.find_element(
            By.CSS_SELECTOR,
            "h2"
        )

        assert get_dom_text(heading), (
            "An activity record has an empty title."
        )

        images = card.find_elements(
            By.CSS_SELECTOR,
            ".activities-image"
        )

        placeholders = card.find_elements(
            By.CSS_SELECTOR,
            ".activities-no-image"
        )

        assert images or placeholders, (
            "An activity record has neither an image "
            "nor a placeholder."
        )

        for image in images:
            assert image.get_attribute("src"), (
                "An activity image has no source."
            )

    print(
        f"\n3.14 Activities content verified. "
        f"Records found: {len(cards)}"
    )


# ============================================================
# 3.14 — CSR PAGE
# ============================================================

def test_3_14_csr_page_loads(driver):

    open_page(driver, "/csr/")

    body = driver.find_element(
        By.TAG_NAME,
        "body"
    )

    assert body.is_displayed(), (
        "CSR page body is not visible."
    )

    text = page_text(driver)

    assert text.strip(), (
        "CSR page contains no visible text."
    )

    assert "404" not in text[:100], (
        "CSR URL appears to have opened a 404 page."
    )

    print("\n3.14 CSR page loaded successfully.")


# ============================================================
# 3.15 — CONTACT INFORMATION AND FUNCTIONALITY
# ============================================================

def test_3_15_contact_information_and_functionality(driver):

    open_page(driver, "/contact/")

    assert_heading_exists(driver, ".contact-hero")
    assert_heading_exists(driver, ".contact-main-section")
    assert_heading_exists(driver, ".contact-information")

    text = page_text(driver)

    # Verify contact page heading and office information.
    assert "contact us" in text
    assert "our offices in bangladesh" in text
    assert "dhaka corporate office" in text
    assert "chittagong" in text
    assert "bimpex limited" in text

    # Verify office cards.
    office_cards = driver.find_elements(
        By.CSS_SELECTOR,
        ".office-card"
    )

    assert len(office_cards) >= 2, (
        f"Expected at least 2 Bangladesh office cards, "
        f"found {len(office_cards)}."
    )

    # Verify USA office.
    assert_heading_exists(driver, ".usa-office-card")

    # Verify map iframe.
    map_iframes = driver.find_elements(
        By.CSS_SELECTOR,
        ".contact-map-area iframe"
    )

    assert map_iframes, (
        "Contact page Google Maps iframe was not found."
    )

    map_src = map_iframes[0].get_attribute("src")

    assert map_src, (
        "Contact page map iframe has no source."
    )

    print("\n3.15 Contact information and map verified.")


# ============================================================
# 3.16 — INVALID URL / CUSTOM 404
# ============================================================

def test_3_16_invalid_url_returns_404(driver):

    invalid_path = "/this-page-does-not-exist-for-testing-404/"

    # Selenium does not directly expose HTTP response status.
    # Use Python's standard library to verify the actual status.
    url = f"{BASE_URL}{invalid_path}"

    try:
        response = urllib.request.urlopen(
            url,
            timeout=WAIT_SECONDS
        )

        status_code = response.status
        response.close()

    except urllib.error.HTTPError as error:
        status_code = error.code

    assert status_code == 404, (
        f"Expected HTTP 404, received HTTP {status_code}."
    )

    # Also open the page in Chrome to verify browser rendering.
    open_page(driver, invalid_path)

    body = driver.find_element(
        By.TAG_NAME,
        "body"
    )

    assert body.is_displayed(), (
        "Invalid URL response body is not visible."
    )

    assert get_dom_text(body), (
        "Invalid URL page has an empty body."
    )

    print(
        "\n3.16 Invalid URL verified. "
        f"HTTP status: {status_code}"
    )