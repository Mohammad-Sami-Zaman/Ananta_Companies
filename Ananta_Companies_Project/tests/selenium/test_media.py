
# ============================================================
# CATEGORY 4 — IMAGE, VIDEO AND MEDIA TESTING
# File: tests/selenium/test_media.py
# ============================================================

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"

WAIT_SECONDS = 20

EXPECTED_VIDEO = (
    f"{BASE_URL}/static/video/MD_Sir_Video.mp4"
)

MEDIA_PAGES = [
    ("/", "Homepage"),
    ("/about/", "About"),
    ("/sub-business/", "Business overview"),
    ("/ananta_garments/", "Ananta Garments"),
    ("/ananta_sportswear/", "Ananta Sportswear"),
    ("/ananta_jeanswear/", "Ananta Jeanswear"),
    ("/abm_fashions/", "ABM Fashions"),
    ("/paradise_washing/", "Paradise Washing"),
    ("/ananta_overseas/", "Ananta Overseas"),
    ("/news/", "News"),
    ("/recognition/", "Recognition"),
    ("/clients/", "Clients"),
    ("/activities/", "Activities"),
    ("/csr/", "CSR"),
]


# ============================================================
# COMMON HELPER FUNCTIONS
# ============================================================

def open_page(driver, path):
    """
    Open a page directly and wait for the document to load.
    """

    driver.get(f"{BASE_URL}{path}")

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


def get_loaded_images(driver):
    """
    Return all image elements currently in the document.
    """

    return driver.find_elements(
        By.CSS_SELECTOR,
        "img"
    )


def scroll_to_element(driver, element):
    """
    Scroll an image into the browser viewport.
    """

    driver.execute_script(
        """
        arguments[0].scrollIntoView({
            block: 'center',
            inline: 'nearest',
            behavior: 'instant'
        });
        """,
        element
    )


def get_image_info(driver, image):
    """
    Collect image-loading and CSS information.
    """

    return driver.execute_script(
        """
        const image = arguments[0];

        const style = getComputedStyle(image);

        const rect = image.getBoundingClientRect();

        return {
            complete: image.complete,

            naturalWidth: image.naturalWidth,

            naturalHeight: image.naturalHeight,

            currentSrc: image.currentSrc,

            src: image.getAttribute('src'),

            loading: image.loading,

            display: style.display,

            visibility: style.visibility,

            opacity: style.opacity,

            width: rect.width,

            height: rect.height
        };
        """,
        image
    )


def wait_for_image_complete(driver, image):
    """
    Wait until the browser finishes attempting to load an image.
    """

    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: d.execute_script(
            "return arguments[0].complete;",
            image
        )
    )


def verify_image_loaded(driver, image):
    """
    Verify that an image has loaded successfully.

    A successful image should have:
    - complete = True
    - naturalWidth > 0
    - naturalHeight > 0
    """

    scroll_to_element(driver, image)

    wait_for_image_complete(driver, image)

    info = get_image_info(driver, image)

    assert info["naturalWidth"] > 0, (
        f"Broken image: "
        f"{info['currentSrc'] or info['src']}"
    )

    assert info["naturalHeight"] > 0, (
        f"Image has invalid natural height: "
        f"{info['currentSrc'] or info['src']}"
    )

    return info


def find_hidden_ancestor(driver, image):
    """
    Identify whether an image or one of its parent elements
    is hidden by CSS.

    Returns information about the first hidden element.
    Returns None if no hidden ancestor is found.
    """

    return driver.execute_script(
        """
        let element = arguments[0];

        while (element && element.nodeType === 1) {

            const style = getComputedStyle(element);

            if (
                style.display === 'none'
                || style.visibility === 'hidden'
                || style.visibility === 'collapse'
                || parseFloat(style.opacity) === 0
            ) {

                return {
                    tag: element.tagName,
                    id: element.id,
                    className: element.className,
                    display: style.display,
                    visibility: style.visibility,
                    opacity: style.opacity
                };
            }

            element = element.parentElement;
        }

        return null;
        """,
        image
    )


def find_about_navigation_link(driver):
    """
    Find the About link using its visible text or destination.

    This avoids relying on an exact text-only XPath.
    """

    def locate_about_link(d):

        links = d.find_elements(
            By.CSS_SELECTOR,
            "a"
        )

        for link in links:

            text = link.text.strip().lower()

            href = (
                link.get_attribute("href") or ""
            ).lower()

            data_url = (
                link.get_attribute("data-url") or ""
            ).lower()

            data_page = (
                link.get_attribute("data-page") or ""
            ).lower()

            is_about_link = (
                text == "about"
                or "/about/" in href
                or "about" in data_url
                or "about" in data_page
            )

            if (
                is_about_link
                and link.is_displayed()
                and link.is_enabled()
            ):

                return link

        return False

    return WebDriverWait(
        driver,
        WAIT_SECONDS
    ).until(locate_about_link)





def navigate_to_about_using_ajax(driver):

    wait = WebDriverWait(driver, WAIT_SECONDS)

    # Locate only the About dropdown button.
    about_dropdown_button = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                "nav.home-navbar button[aria-controls='about-dropdown']"
            )
        )
    )

    assert about_dropdown_button.is_enabled(), (
        "About dropdown button is disabled."
    )

    # Scroll the button into the browser viewport.
    driver.execute_script(
        """
        arguments[0].scrollIntoView({
            block: 'center',
            behavior: 'instant'
        });
        """,
        about_dropdown_button
    )

    # Wait until this specific button is clickable.
    wait.until(
        EC.element_to_be_clickable(about_dropdown_button)
    )

    # Open the About dropdown.
    about_dropdown_button.click()

    # Verify that the dropdown actually opened.
    wait.until(
        lambda d: (
            about_dropdown_button.get_attribute("aria-expanded")
            == "true"
        )
    )

    # Locate the Company Overview link.
    company_overview_link = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                "nav.home-navbar #about-dropdown a[href='/about/']"
            )
        )
    )

    # Click Company Overview.
    wait.until(
        EC.element_to_be_clickable(company_overview_link)
    )

    company_overview_link.click()

    # Wait until the About content appears.
    wait.until(
        lambda d: d.find_elements(
            By.CSS_SELECTOR,
            "#page-content .about-page"
        )
    )

    # Verify the AJAX navigation state.
    current_page = driver.execute_script(
        """
        return sessionStorage.getItem('anantaCurrentPage') || '';
        """
    )

    assert "/about/" in current_page, (
        f"Incorrect AJAX navigation state: {current_page}"
    )

    print("\nAJAX navigation to About page successful.")




def get_video_information(driver, video):
    """
    Collect HTML5 video playback information.
    """

    return driver.execute_script(
        """
        const video = arguments[0];

        return {
            readyState: video.readyState,
            networkState: video.networkState,
            paused: video.paused,
            ended: video.ended,
            muted: video.muted,
            controls: video.controls,
            currentTime: video.currentTime,
            duration: video.duration,
            error: video.error
                ? video.error.code
                : null
        };
        """,
        video
    )


def play_video_and_get_result(driver, video):
    """
    Attempt video playback and return whether the browser
    successfully started playing it.
    """

    return driver.execute_async_script(
        """
        const video = arguments[0];

        const done = arguments[arguments.length - 1];

        video.play().then(
            () => done({
                success: true,
                paused: video.paused,
                readyState: video.readyState
            })
        ).catch(
            error => done({
                success: false,
                paused: video.paused,
                error: error.name + ': ' + error.message
            })
        );
        """,
        video
    )


# ============================================================
# 4.1 — IMAGE LOADING
# ============================================================

@pytest.mark.parametrize(
    "path, page_name",
    MEDIA_PAGES
)
def test_4_1_images_load_successfully(
    driver,
    path,
    page_name
):

    open_page(driver, path)

    images = get_loaded_images(driver)

    if not images:

        pytest.skip(
            f"{page_name} contains no image elements."
        )

    successful_images = 0

    for image in images:

        info = verify_image_loaded(driver, image)

        successful_images += 1

        print(
            f"{page_name}: Image loaded: "
            f"{info['currentSrc']}"
        )

    assert successful_images > 0

    print(
        f"\n4.1 {page_name}: "
        f"{successful_images} images loaded successfully."
    )


# ============================================================
# 4.2 — IMAGE SOURCE
# ============================================================

@pytest.mark.parametrize(
    "path, page_name",
    MEDIA_PAGES
)
def test_4_2_image_sources(
    driver,
    path,
    page_name
):

    open_page(driver, path)

    images = get_loaded_images(driver)

    if not images:

        pytest.skip(
            f"{page_name} contains no image elements."
        )

    for image in images:

        info = verify_image_loaded(driver, image)

        source = info["src"]

        current_source = info["currentSrc"]

        assert source or current_source, (
            f"{page_name}: Image has no source."
        )

        assert current_source, (
            f"{page_name}: Browser did not resolve "
            f"an image source."
        )

        print(
            f"{page_name}: Source verified: "
            f"{current_source}"
        )

    print(
        f"\n4.2 {page_name}: Image sources verified."
    )


# ============================================================
# 4.3 — IMAGE DIMENSIONS
# ============================================================

@pytest.mark.parametrize(
    "path, page_name",
    MEDIA_PAGES
)
def test_4_3_image_dimensions(
    driver,
    path,
    page_name
):

    open_page(driver, path)

    images = get_loaded_images(driver)

    if not images:

        pytest.skip(
            f"{page_name} contains no image elements."
        )

    for image in images:

        info = verify_image_loaded(driver, image)

        assert info["naturalWidth"] > 0

        assert info["naturalHeight"] > 0

        print(
            f"{page_name}: "
            f"{info['naturalWidth']} x "
            f"{info['naturalHeight']}"
        )

    print(
        f"\n4.3 {page_name}: "
        f"Image dimensions verified."
    )


# ============================================================
# 4.4 — BROKEN IMAGE DETECTION
# ============================================================

@pytest.mark.parametrize(
    "path, page_name",
    MEDIA_PAGES
)
def test_4_4_no_broken_images(
    driver,
    path,
    page_name
):

    open_page(driver, path)

    images = get_loaded_images(driver)

    if not images:

        pytest.skip(
            f"{page_name} contains no image elements."
        )

    broken_images = []

    for image in images:

        scroll_to_element(driver, image)

        try:

            wait_for_image_complete(driver, image)

        except Exception:

            broken_images.append(
                image.get_attribute("src")
            )

            continue

        info = get_image_info(driver, image)

        if (
            info["naturalWidth"] == 0
            or info["naturalHeight"] == 0
        ):

            broken_images.append(
                info["currentSrc"] or info["src"]
            )

    assert not broken_images, (
        f"{page_name} has broken images: "
        f"{broken_images}"
    )

    print(
        f"\n4.4 {page_name}: "
        f"No broken images detected."
    )


# ============================================================
# 4.5 — LAZY LOADING
# ============================================================

@pytest.mark.parametrize(
    "path, page_name",
    MEDIA_PAGES
)
def test_4_5_lazy_loaded_images(
    driver,
    path,
    page_name
):

    open_page(driver, path)

    images = get_loaded_images(driver)

    lazy_images = [

        image for image in images

        if (

            image.get_attribute("loading") == "lazy"

            or image.get_attribute("data-src")

            or image.get_attribute("data-lazy-src")

        )
    ]

    if not lazy_images:

        pytest.skip(
            f"{page_name} has no explicitly identifiable "
            f"lazy-loaded images."
        )

    for image in lazy_images:

        scroll_to_element(driver, image)

        wait_for_image_complete(driver, image)

        info = get_image_info(driver, image)

        assert info["naturalWidth"] > 0, (
            f"Lazy image failed to load: "
            f"{info['currentSrc'] or info['src']}"
        )

        print(
            f"{page_name}: Lazy image loaded: "
            f"{info['currentSrc']}"
        )

    print(
        f"\n4.5 {page_name}: "
        f"{len(lazy_images)} lazy-loaded images verified."
    )


# ============================================================
# 4.6 — IMAGE VISIBILITY
# ============================================================

@pytest.mark.parametrize(
    "path, page_name",
    MEDIA_PAGES
)
def test_4_6_image_visibility(
    driver,
    path,
    page_name
):

    open_page(driver, path)

    images = get_loaded_images(driver)

    if not images:

        pytest.skip(
            f"{page_name} contains no image elements."
        )

    visible_images = 0

    intentionally_hidden_images = 0

    for image in images:

        info = verify_image_loaded(driver, image)

        hidden_ancestor = find_hidden_ancestor(
            driver,
            image
        )

        # An image inside an intentionally hidden parent
        # may belong to an inactive carousel slide,
        # hidden tab, or collapsed section.
        #
        # Do not classify it as a broken image.
        # Record it separately for investigation.

        if hidden_ancestor is not None:

            intentionally_hidden_images += 1

            print(
                f"\n4.6 {page_name}: "
                f"Image is inside a CSS-hidden element."
            )

            print(
                f"Image: {info['currentSrc']}"
            )

            print(
                f"Hidden ancestor: {hidden_ancestor}"
            )

            continue

        # If no CSS-hidden ancestor exists,
        # Selenium should consider the image visible.

        assert image.is_displayed(), (
            f"{page_name}: Image is not displayed: "
            f"{info['currentSrc']}"
        )

        assert info["display"] != "none", (
            f"{page_name}: Image has display:none."
        )

        assert info["visibility"] != "hidden", (
            f"{page_name}: Image has visibility:hidden."
        )

        assert info["width"] > 0, (
            f"{page_name}: Image has zero displayed width."
        )

        assert info["height"] > 0, (
            f"{page_name}: Image has zero displayed height."
        )

        visible_images += 1

    assert visible_images > 0 or intentionally_hidden_images > 0, (
        f"{page_name}: No visible or identifiable images found."
    )

    print(
        f"\n4.6 {page_name}: "
        f"{visible_images} visible images verified; "
        f"{intentionally_hidden_images} images inside "
        f"CSS-hidden elements."
    )


# ============================================================
# 4.7 — VIDEO AVAILABILITY
# ============================================================

def test_4_7_homepage_video_exists(driver):

    open_page(driver, "/")

    videos = driver.find_elements(
        By.CSS_SELECTOR,
        "video"
    )

    assert videos, (
        "Homepage video element was not found."
    )

    video = videos[0]

    assert video.is_displayed(), (
        "Homepage video element is not visible."
    )

    print(
        "\n4.7 Homepage video element exists and is visible."
    )


# ============================================================
# 4.8 — VIDEO SOURCE
# ============================================================

def test_4_8_homepage_video_source(driver):

    open_page(driver, "/")

    video = WebDriverWait(
        driver,
        WAIT_SECONDS
    ).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "video")
        )
    )

    source = driver.execute_script(
        """
        const video = arguments[0];

        if (video.currentSrc) {
            return video.currentSrc;
        }

        const sourceElement =
            video.querySelector('source');

        return sourceElement
            ? sourceElement.src
            : video.getAttribute('src');
        """,
        video
    )

    assert source, (
        "Homepage video source is missing."
    )

    assert source.rstrip("/") == EXPECTED_VIDEO.rstrip("/"), (
        f"Incorrect video source. "
        f"Expected: {EXPECTED_VIDEO}, "
        f"Received: {source}"
    )

    print(
        "\n4.8 Homepage video source verified: "
        f"{source}"
    )


# ============================================================
# 4.9 — VIDEO PLAYBACK
# ============================================================

def test_4_9_homepage_video_playback(driver):

    open_page(driver, "/")

    video = WebDriverWait(
        driver,
        WAIT_SECONDS
    ).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "video")
        )
    )

    # Wait for media data to become available.
    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: d.execute_script(
            "return arguments[0].readyState >= 2;",
            video
        )
    )

    initial_info = get_video_information(
        driver,
        video
    )

    assert initial_info["error"] is None, (
        f"Video loading error: {initial_info['error']}"
    )

    # Attempt actual playback.
    playback_result = play_video_and_get_result(
        driver,
        video
    )

    assert playback_result["success"], (
        f"Video playback failed: {playback_result}"
    )

    assert playback_result["paused"] is False, (
        "Browser accepted the play request but video "
        "remained paused."
    )

    print(
        "\n4.9 Homepage video playback verified."
    )

    print(
        "Initial video information:",
        initial_info
    )

    print(
        "Playback result:",
        playback_result
    )


# ============================================================
# 4.10 — VIDEO CONTROLS
# ============================================================

def test_4_10_homepage_video_controls(driver):

    open_page(driver, "/")

    video = WebDriverWait(
        driver,
        WAIT_SECONDS
    ).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "video")
        )
    )

    controls_enabled = driver.execute_script(
        "return arguments[0].controls;",
        video
    )

    assert controls_enabled, (
        "Homepage video controls are not enabled."
    )

    # Pause the video.
    driver.execute_script(
        "arguments[0].pause();",
        video
    )

    assert driver.execute_script(
        "return arguments[0].paused;",
        video
    ), "Video did not pause."

    print(
        "\n4.10 Video pause operation successful."
    )

    # Resume playback.
    playback_result = play_video_and_get_result(
        driver,
        video
    )

    assert playback_result["success"], (
        f"Video failed to resume: {playback_result}"
    )

    assert playback_result["paused"] is False, (
        "Video remained paused after play request."
    )

    print(
        "4.10 Video play operation successful."
    )


# ============================================================
# 4.11 — MEDIA AFTER AJAX NAVIGATION
# ============================================================

def test_4_11_media_after_ajax_navigation(driver):

    # Start at homepage and navigate using the navbar.
    navigate_to_about_using_ajax(driver)

    # Verify the page content.
    about_content = driver.find_element(
        By.CSS_SELECTOR,
        ".about-page"
    )

    assert about_content.is_displayed(), (
        "About content is not visible after AJAX navigation."
    )

    # Verify About page images.
    images = get_loaded_images(driver)

    assert images, (
        "No images found after AJAX navigation to About."
    )

    loaded_count = 0

    for image in images:

        info = verify_image_loaded(driver, image)

        assert info["naturalWidth"] > 0, (
            f"About image failed after AJAX navigation: "
            f"{info['currentSrc']}"
        )

        loaded_count += 1

    assert loaded_count > 0

    print(
        "\n4.11 AJAX navigation verified."
    )

    print(
        f"About images loaded: {loaded_count}"
    )


# ============================================================
# 4.12 — MEDIA AFTER PAGE REFRESH
# ============================================================

def test_4_12_media_after_refresh(driver):

    # First navigate to About through AJAX.
    navigate_to_about_using_ajax(driver)

    # Confirm About content before refresh.
    assert driver.find_elements(
        By.CSS_SELECTOR,
        ".about-page"
    ), "About page was not loaded before refresh."

    # Refresh the current browser page.
    driver.refresh()

    WebDriverWait(
        driver,
        WAIT_SECONDS
    ).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    # The website should restore the About page
    # after refresh using its saved navigation state.
    WebDriverWait(
        driver,
        WAIT_SECONDS
    ).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".about-page")
        )
    )

    images = get_loaded_images(driver)

    assert images, (
        "No About images found after page refresh."
    )

    loaded_count = 0

    for image in images:

        info = verify_image_loaded(driver, image)

        assert info["naturalWidth"] > 0, (
            f"About image failed after refresh: "
            f"{info['currentSrc']}"
        )

        loaded_count += 1

    assert loaded_count > 0

    print(
        "\n4.12 About page media after AJAX navigation "
        "and refresh verified."
    )

    print(
        f"Images loaded after refresh: {loaded_count}"
    )











def test_debug_about_dropdown_button(driver):

    open_page(driver, "/")

    buttons = driver.find_elements(
        By.CSS_SELECTOR,
        "nav.home-navbar button.home-nav-dropdown-link"
    )

    print("\n========== ABOUT DROPDOWN BUTTON DIAGNOSTIC ==========")
    print("Number of matching buttons:", len(buttons))

    for index, button in enumerate(buttons):

        print(f"\nButton {index + 1}")

        print("Text:", button.text)
        print("Displayed:", button.is_displayed())
        print("Enabled:", button.is_enabled())

        details = driver.execute_script(
            """
            const button = arguments[0];

            const rect = button.getBoundingClientRect();
            const style = getComputedStyle(button);

            const centerX = rect.left + rect.width / 2;
            const centerY = rect.top + rect.height / 2;

            const elementAtCenter = document.elementFromPoint(
                centerX,
                centerY
            );

            return {
                html: button.outerHTML,

                rect: {
                    x: rect.x,
                    y: rect.y,
                    width: rect.width,
                    height: rect.height
                },

                display: style.display,
                visibility: style.visibility,
                opacity: style.opacity,
                pointerEvents: style.pointerEvents,
                position: style.position,
                zIndex: style.zIndex,

                ariaExpanded: button.getAttribute("aria-expanded"),

                elementAtCenter: elementAtCenter
                    ? elementAtCenter.outerHTML.substring(0, 500)
                    : null
            };
            """,
            button
        )

        print("Additional details:", details)

    assert buttons, (
        "The About dropdown button was not found."
    )
