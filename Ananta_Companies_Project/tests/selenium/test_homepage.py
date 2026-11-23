
import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = "http://192.168.18.103:8000"
WAIT_TIME = 15


def open_homepage(driver):
    driver.get(BASE_URL)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".ananta-home")
        )
    )


def visible_element(driver, selector):
    return WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, selector)
        )
    )


# ============================================================
# 1.1 — HOMEPAGE LOADING
# ============================================================

def test_1_1_homepage_loading(driver):
    open_homepage(driver)

    assert driver.find_element(
        By.CSS_SELECTOR, ".ananta-home"
    ).is_displayed()

    print("Homepage loaded successfully.")


# ============================================================
# 1.2 — PAGE TITLE
# ============================================================

def test_1_2_page_title(driver):
    open_homepage(driver)

    assert driver.title == "Ananta Companies"

    print("Page title:", driver.title)


# ============================================================
# 1.3 — PAGE HEADING
# ============================================================

def test_1_3_main_heading(driver):
    open_homepage(driver)

    heading = visible_element(driver, ".ah-hero h1")

    assert heading.text.strip() == "Ananta Companies"

    print("Main heading:", heading.text)


# ============================================================
# 1.4 — HERO SECTION
# ============================================================

def test_1_4_hero_section_visible(driver):
    open_homepage(driver)

    hero = visible_element(driver, ".ah-hero")

    assert hero.is_displayed()

    print("Hero section is visible.")


# ============================================================
# 1.5 — HERO BACKGROUND IMAGE
# ============================================================

def test_1_5_hero_background_image(driver):
    open_homepage(driver)

    hero_image = driver.find_element(
        By.CSS_SELECTOR, ".ah-hero__image"
    )

    background_image = driver.execute_script(
        "return window.getComputedStyle(arguments[0]).backgroundImage;",
        hero_image
    )

    assert background_image != "none"
    assert "Intro_pic.jpg" in background_image

    print("Hero background image:", background_image)


# ============================================================
# 1.6 — HERO VIDEO
# ============================================================

def test_1_6_hero_video(driver):
    open_homepage(driver)

    video = visible_element(
        driver, ".ah-about__video-wrap video"
    )

    video_data = driver.execute_script("""
        const video = arguments[0];

        return {
            source: video.currentSrc || video.querySelector("source")?.src,
            readyState: video.readyState,
            networkState: video.networkState,
            error: video.error ? video.error.code : null
        };
    """, video)

    assert video_data["source"]
    assert video_data["error"] is None
    assert video_data["readyState"] >= 1

    print("Video source:", video_data["source"])
    print("Video readyState:", video_data["readyState"])


# ============================================================
# 1.7 — HERO TEXT
# ============================================================


def test_1_7_hero_text(driver):
    open_homepage(driver)

    heading = visible_element(driver, ".ah-hero h1")
    subtitle = visible_element(driver, ".ah-hero h3")
    description = visible_element(driver, ".ah-hero__content p")

    # Normalize whitespace, including line breaks.
    actual_subtitle = " ".join(subtitle.text.split())

    assert heading.text.strip() == "Ananta Companies"

    assert actual_subtitle == (
        "Precision in Production. Confidence in Every Delivery."
    )

    assert "Integrated apparel manufacturing" in description.text

    print("Hero heading, subtitle and description are displayed.")



# ============================================================
# 1.8 — HERO BUTTONS / LINKS
# ============================================================

def test_1_8_hero_buttons(driver):
    open_homepage(driver)

    buttons = driver.find_elements(
        By.CSS_SELECTOR, ".ah-hero__actions a"
    )

    assert len(buttons) > 0

    for button in buttons:
        assert button.is_displayed()
        assert button.is_enabled()
        assert button.get_attribute("href")

        print(
            "Hero link:",
            button.text,
            "->",
            button.get_attribute("href")
        )


# ============================================================
# 1.9 — COMPANY INTRODUCTION
# ============================================================


def test_1_9_company_introduction(driver):
    open_homepage(driver)

    about = visible_element(driver, ".ah-about")
    heading = about.find_element(By.TAG_NAME, "h2")

    actual_heading = " ".join(heading.text.split())

    assert "Building excellence since 1992" in actual_heading
    assert about.text.strip()

    print("Company introduction is displayed.")



# ============================================================
# 1.10 — COMPANY STATISTICS
# ============================================================

def test_1_10_company_statistics(driver):
    open_homepage(driver)

    growth = visible_element(driver, ".ah-growth")

    counters = growth.find_elements(
        By.CSS_SELECTOR, "[data-growth-count]"
    )

    assert len(counters) >= 3

    for counter in counters:
        WebDriverWait(driver, WAIT_TIME).until(
            lambda d: counter.text.strip() != ""
        )

        assert counter.text.strip()

        print("Statistic:", counter.text.strip())


# ============================================================
# 1.11 — GROWTH SECTION / GRAPH
# ============================================================

def test_1_11_growth_section(driver):
    open_homepage(driver)

    growth = visible_element(driver, ".ah-growth")

    chart = growth.find_elements(
        By.CSS_SELECTOR, "svg.ah-growth__svg"
    )

    milestones = growth.find_elements(
        By.CSS_SELECTOR, ".ah-growth__milestone"
    )

    assert len(chart) > 0
    assert len(milestones) >= 1

    print("Growth graph and milestones are present.")


# ============================================================
# 1.12 — BUSINESS SECTION
# ============================================================

def test_1_12_business_section(driver):
    open_homepage(driver)

    business = visible_element(driver, ".ah-capabilities")

    business_rows = business.find_elements(
        By.CSS_SELECTOR, ".ah-business-row"
    )

    assert len(business_rows) > 0

    for row in business_rows:
        assert row.is_displayed()

        heading = row.find_element(By.TAG_NAME, "h3")

        assert heading.text.strip()

        print("Business:", heading.text.strip())


# ============================================================
# 1.13 — CSR SECTION
# ============================================================

@pytest.mark.skip(
    reason="CSR section was not present in the supplied home.html."
)
def test_1_13_csr_section(driver):
    open_homepage(driver)

    csr = visible_element(driver, ".ah-csr")

    assert csr.is_displayed()


# ============================================================
# 1.14 — RECOGNITION SECTION
# ============================================================

@pytest.mark.skip(
    reason="Recognition section was not present in the supplied home.html."
)
def test_1_14_recognition_section(driver):
    open_homepage(driver)

    recognition = visible_element(
        driver, ".ah-recognition"
    )

    assert recognition.is_displayed()


# ============================================================
# 1.15 — FOOTER
# ============================================================

def test_1_15_footer(driver):
    open_homepage(driver)

    footer = visible_element(driver, "footer")

    assert footer.is_displayed()
    assert footer.text.strip()

    print("Footer content is displayed.")


# ============================================================
# 1.16 — BROKEN IMAGES
# ============================================================



def test_1_16_broken_images(driver):
    open_homepage(driver)

    images = driver.find_elements(By.TAG_NAME, "img")

    broken_images = []

    for img in images:

        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            img
        )

        # Wait until the browser finishes loading the image.
        WebDriverWait(driver, WAIT_TIME).until(
            lambda d: d.execute_script("""
                return arguments[0].complete;
            """, img)
        )

        # Check whether the image loaded successfully.
        image_status = driver.execute_script("""
            const img = arguments[0];

            return {
                src: img.currentSrc || img.src,
                complete: img.complete,
                naturalWidth: img.naturalWidth,
                naturalHeight: img.naturalHeight
            };
        """, img)

        if (
            not image_status["complete"]
            or image_status["naturalWidth"] == 0
            or image_status["naturalHeight"] == 0
        ):
            broken_images.append(image_status)

    if broken_images:
        for image in broken_images:
            print("Broken image:", image)

    assert not broken_images, (
        f"Found {len(broken_images)} broken images."
    )

    print(f"Checked {len(images)} HTML images.")
    print("All checked HTML images loaded successfully.")




# ============================================================
# 1.17 — JAVASCRIPT CONSOLE ERRORS
# ============================================================


def test_1_17_javascript_errors(driver):
    open_homepage(driver)

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    browser_logs = driver.get_log("browser")

    javascript_errors = [
        entry for entry in browser_logs
        if (
            entry["level"] == "SEVERE"
            and entry["source"] == "javascript"
        )
    ]

    other_browser_errors = [
        entry for entry in browser_logs
        if (
            entry["level"] == "SEVERE"
            and entry["source"] != "javascript"
        )
    ]

    for error in javascript_errors:
        print("JavaScript error:", error["message"])

    for error in other_browser_errors:
        print(
            "Other browser/resource warning:",
            error["message"]
        )

    assert not javascript_errors, (
        "JavaScript errors detected."
    )

    print("No SEVERE JavaScript console errors detected.")



# ============================================================
# 1.18 — PAGE SCROLLING
# ============================================================


def test_1_18_page_scrolling(driver):
    open_homepage(driver)

    sections = [
        ".ah-hero",
        ".ah-growth",
        ".ah-capabilities",
        ".ah-about",
        ".ah-process",
        ".ah-products",
    ]

    for selector in sections:
        elements = driver.find_elements(
            By.CSS_SELECTOR, selector
        )

        assert elements, f"Section not found: {selector}"

        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            elements[0]
        )

        assert elements[0].is_displayed()

        print("Reached section:", selector)

    # Also check that the footer can be reached.
    footer = visible_element(driver, "footer")

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        footer
    )

    assert footer.is_displayed()

    print("Reached footer.")



# ============================================================
# 1.19 — PAGE REFRESH
# ============================================================

def test_1_19_page_refresh(driver):
    open_homepage(driver)

    driver.refresh()

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".ah-hero")
        )
    )

    assert driver.title == "Ananta Companies"

    print("Homepage works after refresh.")


# ============================================================
# 1.20 — DIRECT URL ACCESS
# ============================================================

def test_1_20_direct_url_access(driver):
    driver.get(BASE_URL)

    WebDriverWait(driver, WAIT_TIME).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".ah-hero")
        )
    )

    assert driver.current_url.rstrip("/") == BASE_URL.rstrip("/")

    print("Direct homepage URL access successful.")
