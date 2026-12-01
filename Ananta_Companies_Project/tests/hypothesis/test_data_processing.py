
from datetime import date, timedelta

import pytest

from django.test import Client
from django.utils import timezone

from hypothesis import (
    given,
    settings,
    HealthCheck,
    strategies as st,
)

from selenium import webdriver
from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from Ananta_app.models import Job, machines

from Ananta_app.utils.calculations import (
    calculate_percentage,
    calculate_employee_count,
    calculate_production_quantity,
    calculate_average_production,
)


# ============================================================
# CONSTANTS
# ============================================================

WAIT_TIME = 15
PAGE_SIZE = 6


# ============================================================
# SELENIUM DRIVER FIXTURE
# ============================================================

@pytest.fixture
def driver():

    options = Options()

    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    browser = webdriver.Chrome(options=options)

    try:
        yield browser
    finally:
        browser.quit()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def create_job(title="Test Job", deadline=None):

    return Job.objects.create(
        title=title,
        department="Testing",
        location="Dhaka",
        employment_type="full_time",
        vacancy=2,
        salary="Negotiable",
        description="Test job description",
        requirements="Test job requirements",
        deadline=deadline,
    )


def visible_machine_count(driver):

    return len(
        driver.find_elements(
            By.CSS_SELECTOR,
            ".machine-card:not([hidden])",
        )
    )


def get_current_machine_page(driver):

    current_button = driver.find_element(
        By.CSS_SELECTOR,
        '.machines-pagination [aria-current="page"]',
    )

    return int(current_button.text)


def click_machine_pagination_button(driver, aria_label):

    button_locator = (
        By.CSS_SELECTOR,
        f'.machines-pagination [aria-label="{aria_label}"]',
    )

    wait = WebDriverWait(driver, WAIT_TIME)

    # Wait until the button is clickable.
    button = wait.until(
        EC.element_to_be_clickable(button_locator)
    )

    # Bring the button into the visible browser area.
    driver.execute_script(
        """
        arguments[0].scrollIntoView({
            behavior: 'instant',
            block: 'center',
            inline: 'center'
        });
        """,
        button,
    )

    # Check clickability again after scrolling.
    button = wait.until(
        EC.element_to_be_clickable(button_locator)
    )

    try:
        # Prefer a normal Selenium click.
        button.click()

    except ElementClickInterceptedException:

        # Fallback if another element intercepts the click.
        button = driver.find_element(*button_locator)

        driver.execute_script(
            "arguments[0].click();",
            button,
        )


def wait_for_machine_page(driver, expected_page):

    def page_is_ready(browser):

        # Check the active pagination button.
        current_page = get_current_machine_page(browser)

        if current_page != expected_page:
            return False

        # Find the machines grid.
        grid = browser.find_element(
            By.CSS_SELECTOR,
            ".machines-grid",
        )

        # Wait until the pagination animation finishes.
        animation_finished = browser.execute_script(
            "return arguments[0].style.minHeight === '';",
            grid,
        )

        return animation_finished

    WebDriverWait(driver, WAIT_TIME).until(
        page_is_ready
    )


# ============================================================
# 10.1 - PERCENTAGE CALCULATION
# ============================================================

@pytest.mark.parametrize(
    "part,total,expected",
    [
        (50, 100, 50),
        (25, 100, 25),
        (75, 100, 75),
        (1, 4, 25),
        (0, 100, 0),
        (100, 100, 100),
    ],
)
def test_10_1_percentage_calculation(part, total, expected):

    result = calculate_percentage(part, total)

    assert result == pytest.approx(expected)


@given(
    part=st.integers(min_value=0, max_value=100000),
    total=st.integers(min_value=1, max_value=100000),
)
def test_10_1_random_percentage_calculation(part, total):

    result = calculate_percentage(part, total)

    expected = (part / total) * 100

    assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "part,total",
    [
        (10, 0),
        (50, 0),
        (100, 0),
    ],
)
def test_10_1_percentage_with_zero_total(part, total):

    with pytest.raises(ValueError):
        calculate_percentage(part, total)


# ============================================================
# 10.2 - EMPLOYEE COUNT CALCULATIONS
# ============================================================

@given(
    employee_counts=st.lists(
        st.integers(min_value=0, max_value=10000),
        min_size=1,
        max_size=20,
    )
)
def test_10_2_employee_count_calculation(employee_counts):

    result = calculate_employee_count(employee_counts)

    expected_total = sum(employee_counts)

    assert result == expected_total


def test_10_2_empty_employee_count():

    result = calculate_employee_count([])

    assert result == 0


def test_10_2_negative_employee_count():

    with pytest.raises(ValueError):
        calculate_employee_count([100, -5, 200])


# ============================================================
# 10.3 - PRODUCTION QUANTITY CALCULATIONS
# ============================================================

@given(
    production_units=st.lists(
        st.integers(min_value=0, max_value=100000),
        min_size=1,
        max_size=30,
    )
)
def test_10_3_production_quantity_calculation(production_units):

    result = calculate_production_quantity(production_units)

    expected_total = sum(production_units)

    assert result == expected_total


def test_10_3_empty_production_quantity():

    result = calculate_production_quantity([])

    assert result == 0


def test_10_3_negative_production_quantity():

    with pytest.raises(ValueError):
        calculate_production_quantity([1000, -100, 2000])


# ============================================================
# 10.4 - AVERAGE PRODUCTION CALCULATION
# ============================================================

@given(
    daily_production=st.lists(
        st.integers(min_value=0, max_value=100000),
        min_size=1,
        max_size=30,
    )
)
def test_10_4_average_production_calculation(daily_production):

    result = calculate_average_production(daily_production)

    expected_average = (
        sum(daily_production) / len(daily_production)
    )

    assert result == pytest.approx(expected_average)


def test_10_4_empty_production_data():

    with pytest.raises(ValueError):
        calculate_average_production([])


def test_10_4_negative_production_data():

    with pytest.raises(ValueError):
        calculate_average_production([100, -50, 200])


# ============================================================
# 10.5 - SORTING RECORDS
# ============================================================

@pytest.mark.django_db
def test_10_5_jobs_sorted_by_newest_created_at():

    older_job = create_job("Older Job")
    middle_job = create_job("Middle Job")
    newer_job = create_job("Newer Job")

    now = timezone.now()

    Job.objects.filter(pk=older_job.pk).update(
        created_at=now - timedelta(days=3)
    )

    Job.objects.filter(pk=middle_job.pk).update(
        created_at=now - timedelta(days=2)
    )

    Job.objects.filter(pk=newer_job.pk).update(
        created_at=now - timedelta(days=1)
    )

    response = Client().get("/jobs/")

    assert response.status_code == 200

    content = response.content.decode()

    older_position = content.index("Older Job")
    middle_position = content.index("Middle Job")
    newer_position = content.index("Newer Job")

    assert newer_position < middle_position < older_position


# ============================================================
# 10.6 - FILTERING RECORDS
# ============================================================

@pytest.mark.django_db
@given(
    keyword=st.sampled_from(
        ["Developer", "Designer", "Manager", "Engineer"]
    )
)
def test_10_6_filter_jobs_by_title(keyword):

    Job.objects.all().delete()

    create_job(f"{keyword} Position")
    create_job("Unrelated Position")

    matching_jobs = Job.objects.filter(
        title__icontains=keyword
    )

    assert matching_jobs.count() == 1

    assert keyword.lower() in (
        matching_jobs.first().title.lower()
    )


# ============================================================
# 10.7 - MACHINES PAGINATION
# ============================================================

@pytest.mark.django_db(transaction=True)
@settings(
    max_examples=5,
    deadline=None,
    suppress_health_check=[
        HealthCheck.function_scoped_fixture,
    ],
)
@given(
    machine_count=st.integers(
        min_value=7,
        max_value=30,
    )
)
def test_10_7_machines_pagination(
    driver,
    live_server,
    machine_count,
):

    # --------------------------------------------------------
    # CREATE RANDOM MACHINE DATA
    # --------------------------------------------------------

    machines.objects.all().delete()

    machine_records = [
        machines(
            name=f"Test Machine {i}",
            unit_number=str(i),
        )
        for i in range(1, machine_count + 1)
    ]

    machines.objects.bulk_create(machine_records)

    # --------------------------------------------------------
    # OPEN MACHINES PAGE
    # --------------------------------------------------------

    driver.get(
        f"{live_server.url}/machines/"
    )

    WebDriverWait(driver, WAIT_TIME).until(
        lambda browser: (
            browser.find_element(
                By.CSS_SELECTOR,
                ".machines-pagination",
            ).is_displayed()
        )
    )

    expected_pages = (
        machine_count + PAGE_SIZE - 1
    ) // PAGE_SIZE

    # --------------------------------------------------------
    # 10.7.1 - FIRST PAGE
    # --------------------------------------------------------

    assert get_current_machine_page(driver) == 1

    assert visible_machine_count(driver) == PAGE_SIZE

    # --------------------------------------------------------
    # 10.7.2 - NEXT PAGE
    # --------------------------------------------------------

    click_machine_pagination_button(
        driver,
        "Next page",
    )

    wait_for_machine_page(driver, 2)

    assert get_current_machine_page(driver) == 2

    expected_second_page_count = min(
        PAGE_SIZE,
        machine_count - PAGE_SIZE,
    )

    assert (
        visible_machine_count(driver)
        == expected_second_page_count
    )

    # --------------------------------------------------------
    # 10.7.3 - PREVIOUS PAGE
    # --------------------------------------------------------

    click_machine_pagination_button(
        driver,
        "Previous page",
    )

    wait_for_machine_page(driver, 1)

    assert get_current_machine_page(driver) == 1

    assert visible_machine_count(driver) == PAGE_SIZE

    # --------------------------------------------------------
    # 10.7.4 - LAST PAGE
    # --------------------------------------------------------

    for page_number in range(2, expected_pages + 1):

        click_machine_pagination_button(
            driver,
            "Next page",
        )

        wait_for_machine_page(
            driver,
            page_number,
        )

    remaining = machine_count % PAGE_SIZE

    expected_last_page_count = (
        remaining if remaining else PAGE_SIZE
    )

    assert get_current_machine_page(driver) == expected_pages

    assert (
        visible_machine_count(driver)
        == expected_last_page_count
    )

    # --------------------------------------------------------
    # 10.7.5 - PAGINATION BOUNDARIES
    # --------------------------------------------------------

    next_button = driver.find_element(
        By.CSS_SELECTOR,
        '.machines-pagination [aria-label="Next page"]',
    )

    previous_button = driver.find_element(
        By.CSS_SELECTOR,
        '.machines-pagination [aria-label="Previous page"]',
    )

    assert not next_button.is_enabled()

    assert previous_button.is_enabled()

    # Return to the first page.

    for page_number in range(
        expected_pages - 1,
        0,
        -1,
    ):

        click_machine_pagination_button(
            driver,
            "Previous page",
        )

        wait_for_machine_page(
            driver,
            page_number,
        )

    next_button = driver.find_element(
        By.CSS_SELECTOR,
        '.machines-pagination [aria-label="Next page"]',
    )

    previous_button = driver.find_element(
        By.CSS_SELECTOR,
        '.machines-pagination [aria-label="Previous page"]',
    )

    assert not previous_button.is_enabled()

    assert next_button.is_enabled()

    assert get_current_machine_page(driver) == 1

    assert visible_machine_count(driver) == PAGE_SIZE

    # --------------------------------------------------------
    # 10.7.6 - RANDOM DATASET PAGE CALCULATION
    # --------------------------------------------------------

    assert expected_pages == (
        (machine_count + PAGE_SIZE - 1) // PAGE_SIZE
    )

    assert machines.objects.count() == machine_count


# ============================================================
# 10.8 - DATE CALCULATIONS
# ============================================================

@pytest.mark.django_db
@given(
    days=st.integers(
        min_value=0,
        max_value=3650,
    )
)
def test_10_8_job_deadline_date_persistence(days):

    Job.objects.all().delete()

    deadline = date.today() + timedelta(days=days)

    job = create_job(
        title="Deadline Test Job",
        deadline=deadline,
    )

    job.refresh_from_db()

    assert job.deadline == deadline

    assert isinstance(job.deadline, date)


# ============================================================
# 10.9 - EMPTY DATASET
# ============================================================

@pytest.mark.django_db
def test_10_9_empty_job_dataset():

    Job.objects.all().delete()

    assert Job.objects.count() == 0

    response = Client().get("/jobs/")

    assert response.status_code == 200

    assert Job.objects.count() == 0


# ============================================================
# 10.10 - LARGE DATASETS
# ============================================================

@pytest.mark.django_db
@given(
    number_of_jobs=st.integers(
        min_value=50,
        max_value=150,
    )
)
def test_10_10_large_job_dataset_processing(number_of_jobs):

    Job.objects.all().delete()

    # Generate large dataset.

    jobs = [
        Job(
            title=f"Generated Job {i}",
            department="Testing",
            location="Dhaka",
            employment_type="full_time",
            vacancy=1,
            salary="Negotiable",
            description="Generated job description",
            requirements="Generated job requirements",
        )
        for i in range(number_of_jobs)
    ]

    # Insert records in bulk.

    Job.objects.bulk_create(jobs)

    # Verify database record count.

    assert Job.objects.count() == number_of_jobs

    # Verify public job listing.

    response = Client().get("/jobs/")

    assert response.status_code == 200

    content = response.content.decode()

    assert "Generated Job 0" in content

    assert (
        f"Generated Job {number_of_jobs - 1}"
        in content
    )

    assert Job.objects.count() == number_of_jobs
