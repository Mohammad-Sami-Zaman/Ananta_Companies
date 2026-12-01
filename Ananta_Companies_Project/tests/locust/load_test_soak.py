
import random
import re
from urllib.parse import urljoin, urlsplit

from locust import HttpUser, task, between, LoadTestShape


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"

# Public pages of the Ananta Companies website
PUBLIC_PAGES = [
    "/",
    "/about/",
    "/sub-business/",
    "/jobs/",
    "/contact/",
    "/recognition/",
    "/clients/",
    "/jeans/",
    "/shorts/",
    "/kids/",
    "/directors/",
    "/activities/",
    "/csr/",
    "/machines/",
    "/ananta_garments/",
    "/ananta_sportswear/",
    "/ananta_jeanswear/",
    "/abm_fashions/",
    "/paradise_washing/",
    "/ananta_overseas/",
    "/environment/",
    "/social/",
    "/safety/",
    "/glance/",
    "/news/",
]

REQUEST_TIMEOUT = 20

# Wait 1–3 seconds between tasks
WAIT_MIN = 1
WAIT_MAX = 3


# ============================================================
# SOAK TEST CONFIGURATION
# ============================================================

SOAK_TESTS = {
    "5.1": {
        "name": "10_users_30_minutes",
        "users": 10,
        "duration": 30 * 60,
        "spawn_rate": 2,
    },
    "5.2": {
        "name": "25_users_1_hour",
        "users": 25,
        "duration": 10 * 60,
        "spawn_rate": 5,
    },
    "5.3": {
        "name": "50_users_2_hours",
        "users": 50,
        "duration": 10 * 60,
        "spawn_rate": 5,
    },
}


# ============================================================
# SELECT TEST SCENARIO
# ============================================================

# Change this value before running each test:
# "5.1", "5.2", "5.3", or "5.4"

SELECTED_TEST = "5.3"

TEST_CONFIG = SOAK_TESTS[SELECTED_TEST]


# ============================================================
# HELPER: CHECK INTERNAL REDIRECTS
# ============================================================

def is_internal_url(url):
    parsed = urlsplit(url)

    if not parsed.netloc:
        return True

    base = urlsplit(BASE_URL)

    return (
        parsed.scheme == base.scheme
        and parsed.netloc == base.netloc
    )


# ============================================================
# LOCUST USER
# ============================================================

class AnantaSoakUser(HttpUser):

    wait_time = between(WAIT_MIN, WAIT_MAX)

    host = BASE_URL

    @task
    def browse_public_pages(self):

        page = random.choice(PUBLIC_PAGES)

        with self.client.get(
            page,
            name=page,
            timeout=REQUEST_TIMEOUT,
            catch_response=True,
            allow_redirects=True,
        ) as response:

            if response.status_code == 200:

                # Detect unexpected external redirects
                if not is_internal_url(response.url):
                    response.failure(
                        "Unexpected external redirect"
                    )
                    return

                response.success()

            else:
                response.failure(
                    f"HTTP {response.status_code}"
                )


# ============================================================
# SOAK TEST LOAD SHAPE
# ============================================================

class SoakTestShape(LoadTestShape):

    def __init__(self):

        super().__init__()

        self.test_start_time = None

        self.target_users = TEST_CONFIG["users"]
        self.spawn_rate = TEST_CONFIG["spawn_rate"]
        self.duration = TEST_CONFIG["duration"]

    def tick(self):

        if self.test_start_time is None:
            self.test_start_time = self.get_run_time()

        elapsed_time = self.get_run_time() - self.test_start_time

        # Test continues with a fixed number of users
        if elapsed_time < self.duration:

            return (
                self.target_users,
                self.spawn_rate
            )

        # Stop the test after the selected duration
        return None
