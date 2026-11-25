
import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException,
    StaleElementReferenceException,
)


BASE_URL = "http://192.168.18.103:8000"
WAIT_TIME = 20

ADMIN_LOGIN_URL = (
    BASE_URL + "/control-ajan/any-routes/admin_login/"
)

BROWSERS = ["chrome", "firefox", "edge"]

VIEWPORTS = [
    (1920, 1080),
    (1366, 768),
    (1024, 768),
    (768, 1024),
    (430, 932),
    (390, 844),
    (360, 800),
]


# =========================================================
# 1. BROWSER SETUP
# =========================================================

def create_browser(browser_name):

    if browser_name == "chrome":

        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1366,900")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")

        return webdriver.Chrome(options=options)

    elif browser_name == "firefox":

        options = webdriver.FirefoxOptions()
        options.add_argument("-headless")

        return webdriver.Firefox(options=options)

    elif browser_name == "edge":

        options = webdriver.EdgeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1366,900")
        options.add_argument("--disable-gpu")

        return webdriver.Edge(options=options)

    raise ValueError(
        f"Unsupported browser: {browser_name}"
    )


@pytest.fixture
def cross_browser_driver(request):

    browser_name = request.param
    driver = None

    try:
        driver = create_browser(browser_name)

        driver.set_window_size(1366, 900)
        driver.set_page_load_timeout(40)

        yield driver

    except WebDriverException as error:

        pytest.fail(
            f"{browser_name.title()} browser error: {error}"
        )

    finally:

        if driver is not None:
            driver.quit()


# =========================================================
# 2. COMMON HELPERS
# =========================================================

def open_homepage(driver):

    driver.get(BASE_URL + "/")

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


def get_body_text(driver):

    try:
        return driver.find_element(
            By.TAG_NAME, "body"
        ).text.lower()

    except (
        WebDriverException,
        StaleElementReferenceException,
    ):
        return ""


def dashboard_content_loaded(driver):

    body_text = get_body_text(driver)

    return (
        "content management" in body_text
        and "quick actions" in body_text
    )


def admin_dashboard_loaded(driver):

    return dashboard_content_loaded(driver)


def click_dashboard_navigation(driver):

    """
    The project uses AJAX navigation on some pages.
    After login, explicitly click the Dashboard link
    if the dashboard content has not appeared yet.
    """

    if dashboard_content_loaded(driver):
        return True

    dashboard_links = driver.find_elements(
        By.XPATH,
        "//a[contains("
        "translate(normalize-space(.),"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
        "'abcdefghijklmnopqrstuvwxyz'),"
        "'dashboard')]"
    )

    for link in dashboard_links:

        try:

            if not link.is_displayed():
                continue

            link.click()

            WebDriverWait(driver, WAIT_TIME).until(
                dashboard_content_loaded
            )

            return True

        except (
            TimeoutException,
            WebDriverException,
            StaleElementReferenceException,
        ):
            continue

    return dashboard_content_loaded(driver)


def login_admin(driver, admin_credentials):

    driver.get(ADMIN_LOGIN_URL)

    wait = WebDriverWait(driver, WAIT_TIME)

    # If this browser session is already authenticated,
    # check whether dashboard content is already available.
    if dashboard_content_loaded(driver):
        return

    username = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                "input[name='username'], input[type='text']"
            )
        )
    )

    password = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                "input[name='password'], input[type='password']"
            )
        )
    )

    username.clear()
    username.send_keys(admin_credentials.username)

    password.clear()
    password.send_keys(admin_credentials.password)

    login_form = password.find_element(
        By.XPATH,
        "./ancestor::form"
    )

    login_form.submit()

    # First wait for dashboard content after login.
    try:

        wait.until(dashboard_content_loaded)

    except TimeoutException:

        # Some pages use AJAX navigation.
        # Try the Dashboard navigation link.
        dashboard_opened = click_dashboard_navigation(
            driver
        )

        assert dashboard_opened, (
            "Login may have completed, but dashboard "
            "content could not be opened."
        )

    assert dashboard_content_loaded(driver), (
        "Admin dashboard content did not load."
    )


def find_career_application_link(driver):

    links = driver.find_elements(
        By.CSS_SELECTOR,
        "a[href*='/apply/']"
    )

    for link in links:

        try:

            if link.is_displayed():
                return link

        except StaleElementReferenceException:
            continue

    return None


def wait_for_page_after_resize(driver):

    WebDriverWait(driver, WAIT_TIME).until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )


# =========================================================
# 14.1 — HOMEPAGE IN CHROME
# =========================================================

def test_14_1_homepage_chrome():

    driver = create_browser("chrome")

    try:

        open_homepage(driver)

        assert driver.current_url.startswith(BASE_URL)

        assert driver.find_element(
            By.TAG_NAME, "body"
        ).is_displayed()

        print(
            "14.1 Homepage loaded successfully in Chrome."
        )

    finally:
        driver.quit()


# =========================================================
# 14.2 — HOMEPAGE IN FIREFOX
# =========================================================

def test_14_2_homepage_firefox():

    driver = create_browser("firefox")

    try:

        open_homepage(driver)

        assert driver.current_url.startswith(BASE_URL)

        assert driver.find_element(
            By.TAG_NAME, "body"
        ).is_displayed()

        print(
            "14.2 Homepage loaded successfully in Firefox."
        )

    finally:
        driver.quit()


# =========================================================
# 14.3 — HOMEPAGE IN EDGE
# =========================================================

def test_14_3_homepage_edge():

    driver = create_browser("edge")

    try:

        open_homepage(driver)

        assert driver.current_url.startswith(BASE_URL)

        assert driver.find_element(
            By.TAG_NAME, "body"
        ).is_displayed()

        print(
            "14.3 Homepage loaded successfully in Edge."
        )

    finally:
        driver.quit()


# =========================================================
# 14.4 — NAVIGATION IN ALL BROWSERS
# =========================================================

@pytest.mark.parametrize(
    "cross_browser_driver",
    BROWSERS,
    indirect=True,
)
def test_14_4_navigation(cross_browser_driver):

    driver = cross_browser_driver

    open_homepage(driver)

    nav_links = driver.find_elements(
        By.CSS_SELECTOR,
        "nav a[href]"
    )

    usable_links = [
        link
        for link in nav_links
        if link.is_displayed()
        and link.get_attribute("href")
        and link.get_attribute("href").startswith(BASE_URL)
    ]

    assert usable_links, (
        "No visible internal navigation links were found."
    )

    navigation_worked = False

    for link in usable_links:

        try:

            link.click()

            WebDriverWait(driver, WAIT_TIME).until(
                EC.presence_of_element_located(
                    (By.TAG_NAME, "body")
                )
            )

            assert driver.find_element(
                By.TAG_NAME, "body"
            ).is_displayed()

            navigation_worked = True
            break

        except (
            WebDriverException,
            StaleElementReferenceException,
        ):
            continue

    assert navigation_worked, (
        f"Navigation did not work in {driver.name}."
    )

    print(
        f"14.4 Navigation works in {driver.name}."
    )


# =========================================================
# 14.5 — CAREER APPLICATION FORM IN ALL BROWSERS
# =========================================================

@pytest.mark.parametrize(
    "cross_browser_driver",
    BROWSERS,
    indirect=True,
)
def test_14_5_career_form(cross_browser_driver):

    driver = cross_browser_driver

    driver.get(BASE_URL + "/jobs/")

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    application_link = find_career_application_link(
        driver
    )

    if application_link is None:

        pytest.skip(
            "No visible job application link containing "
            "'/apply/' was found on the jobs page."
        )

    application_link.click()

    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "form")
        )
    )

    visible_forms = [
        form
        for form in driver.find_elements(
            By.TAG_NAME, "form"
        )
        if form.is_displayed()
    ]

    assert visible_forms, (
        "Career application form is not visible."
    )

    controls = visible_forms[0].find_elements(
        By.CSS_SELECTOR,
        "input, textarea, select"
    )

    assert controls, (
        "No form input controls were found."
    )

    print(
        f"14.5 Career form loads in {driver.name}."
    )


# =========================================================
# 14.6 — ADMIN LOGIN IN ALL BROWSERS
# =========================================================

@pytest.mark.parametrize(
    "cross_browser_driver",
    BROWSERS,
    indirect=True,
)
def test_14_6_admin_login(
    cross_browser_driver,
    admin_credentials,
):

    driver = cross_browser_driver

    login_admin(
        driver,
        admin_credentials
    )

    assert dashboard_content_loaded(driver), (
        "Admin login did not open the dashboard."
    )

    print(
        f"14.6 Admin login works in {driver.name}."
    )


# =========================================================
# 14.7 — ADMIN DASHBOARD IN ALL BROWSERS
# =========================================================

@pytest.mark.parametrize(
    "cross_browser_driver",
    BROWSERS,
    indirect=True,
)
def test_14_7_admin_dashboard(
    cross_browser_driver,
    admin_credentials,
):

    driver = cross_browser_driver

    login_admin(
        driver,
        admin_credentials
    )

    # Wait for dashboard content, not only the navigation menu.
    WebDriverWait(driver, WAIT_TIME).until(
        dashboard_content_loaded
    )

    body_text = get_body_text(driver)

    assert "content management" in body_text
    assert "quick actions" in body_text

    assert admin_dashboard_loaded(driver)

    print(
        f"14.7 Admin dashboard loads in {driver.name}."
    )


# =========================================================
# 14.8 — IMAGE AND VIDEO IN ALL BROWSERS
# =========================================================

@pytest.mark.parametrize(
    "cross_browser_driver",
    BROWSERS,
    indirect=True,
)
def test_14_8_images_and_video(cross_browser_driver):

    driver = cross_browser_driver

    open_homepage(driver)

    images = driver.find_elements(
        By.TAG_NAME,
        "img"
    )

    assert images, (
        "No images were found on the homepage."
    )

    loaded_images = 0

    for index in range(len(images)):

        try:

            # Re-fetch the image because lazy loading or
            # DOM updates can make old elements stale.
            current_images = driver.find_elements(
                By.TAG_NAME,
                "img"
            )

            if index >= len(current_images):
                continue

            img = current_images[index]

            if not img.is_displayed():
                continue

            driver.execute_script(
                """
                arguments[0].scrollIntoView({
                    block: 'center'
                });
                """,
                img
            )

            WebDriverWait(driver, WAIT_TIME).until(
                lambda d: d.execute_script(
                    """
                    return arguments[0].complete;
                    """,
                    img
                )
            )

            image_loaded = driver.execute_script(
                """
                return arguments[0].complete &&
                       arguments[0].naturalWidth > 0 &&
                       arguments[0].naturalHeight > 0;
                """,
                img
            )

            if image_loaded:
                loaded_images += 1

        except (
            WebDriverException,
            StaleElementReferenceException,
            TimeoutException,
        ):
            continue

    assert loaded_images > 0, (
        "No visible homepage images loaded successfully."
    )

    videos = driver.find_elements(
        By.TAG_NAME,
        "video"
    )

    visible_videos = [
        video
        for video in videos
        if video.is_displayed()
    ]

    for video in visible_videos:

        video_source = driver.execute_script(
            """
            return arguments[0].currentSrc ||
                   arguments[0].getAttribute('src') ||
                   (
                       arguments[0].querySelector('source')
                       ? arguments[0].querySelector('source').src
                       : ''
                   );
            """,
            video
        )

        assert video_source, (
            "A visible video element has no source."
        )

    print(
        f"14.8 {loaded_images} images loaded and "
        f"{len(visible_videos)} visible videos found "
        f"in {driver.name}."
    )


# =========================================================
# 14.9 — RESPONSIVE LAYOUT IN ALL BROWSERS
# =========================================================

@pytest.mark.parametrize(
    "cross_browser_driver",
    BROWSERS,
    indirect=True,
)
def test_14_9_responsive_layout(cross_browser_driver):

    driver = cross_browser_driver

    open_homepage(driver)

    for requested_width, requested_height in VIEWPORTS:

        # Resize the browser window.
        driver.set_window_size(
            requested_width,
            requested_height
        )

        wait_for_page_after_resize(driver)

        # Read the actual viewport dimensions.
        # Do not assume innerWidth equals the requested
        # outer browser-window width.
        dimensions = driver.execute_script(
            """
            return {
                viewportWidth:
                    document.documentElement.clientWidth,

                viewportHeight:
                    document.documentElement.clientHeight,

                innerWidth:
                    window.innerWidth,

                outerWidth:
                    window.outerWidth,

                documentWidth:
                    document.documentElement.scrollWidth,

                bodyWidth:
                    document.body.scrollWidth
            };
            """
        )

        actual_width = dimensions["viewportWidth"]
        actual_height = dimensions["viewportHeight"]

        assert actual_width > 0, (
            f"Invalid viewport width in {driver.name}: "
            f"{dimensions}"
        )

        assert actual_height > 0, (
            f"Invalid viewport height in {driver.name}: "
            f"{dimensions}"
        )

        # Check for horizontal overflow.
        assert (
            dimensions["documentWidth"]
            <= actual_width + 2
        ), (
            f"Horizontal document overflow in {driver.name}. "
            f"Requested: {requested_width}x{requested_height}. "
            f"Actual dimensions: {dimensions}"
        )

        assert (
            dimensions["bodyWidth"]
            <= actual_width + 2
        ), (
            f"Horizontal body overflow in {driver.name}. "
            f"Requested: {requested_width}x{requested_height}. "
            f"Actual dimensions: {dimensions}"
        )

        print(
            f"14.9 {driver.name}: "
            f"Requested {requested_width}x{requested_height}; "
            f"actual viewport {actual_width}x{actual_height}; "
            f"no horizontal overflow."
        )


# =========================================================
# 14.10 — JAVASCRIPT FUNCTIONALITY IN ALL BROWSERS
# =========================================================

@pytest.mark.parametrize(
    "cross_browser_driver",
    BROWSERS,
    indirect=True,
)
def test_14_10_javascript_functionality(
    cross_browser_driver
):

    driver = cross_browser_driver

    open_homepage(driver)

    js_result = driver.execute_script(
        """
        return {
            enabled: typeof window !== 'undefined',
            readyState: document.readyState,
            title: document.title,
            bodyExists: !!document.body,
            bodyText: document.body
                ? document.body.innerText
                : ''
        };
        """
    )

    assert js_result["enabled"] is True
    assert js_result["readyState"] == "complete"
    assert js_result["bodyExists"] is True

    assert js_result["bodyText"].strip(), (
        "JavaScript could not read homepage content."
    )

    # Check mobile navigation toggle, if available.
    driver.set_window_size(390, 844)

    toggles = driver.find_elements(
        By.CSS_SELECTOR,
        ".navbar-toggler, "
        ".navbar-toggle, "
        "[data-bs-toggle='collapse'], "
        "[data-toggle='collapse']"
    )

    visible_toggles = [
        toggle
        for toggle in toggles
        if toggle.is_displayed()
    ]

    if visible_toggles:

        toggle = visible_toggles[0]

        try:

            previous_state = toggle.get_attribute(
                "aria-expanded"
            )

            toggle.click()

            if previous_state in ["true", "false"]:

                expected_state = (
                    "false"
                    if previous_state == "true"
                    else "true"
                )

                WebDriverWait(
                    driver,
                    WAIT_TIME
                ).until(
                    lambda d: toggle.get_attribute(
                        "aria-expanded"
                    ) == expected_state
                )

        except (
            WebDriverException,
            StaleElementReferenceException,
        ) as error:

            pytest.fail(
                f"Mobile navigation toggle failed in "
                f"{driver.name}: {error}"
            )

    print(
        f"14.10 JavaScript execution works in {driver.name}."
    )
