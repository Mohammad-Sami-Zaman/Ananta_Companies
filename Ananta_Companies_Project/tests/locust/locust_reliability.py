
import time

from locust import HttpUser, task, between


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"

REQUEST_TIMEOUT = 10


# ============================================================
# RELIABILITY TEST USER
# ============================================================

class AnantaReliabilityUser(HttpUser):

    host = BASE_URL

    wait_time = between(1, 2)

    # --------------------------------------------------------
    # 9.1 - HTTP 500 UNDER LOAD
    # --------------------------------------------------------

    @task(3)
    def test_http_500(self):

        self.check_valid_page(
            "/",
            "9.1 Homepage - HTTP 500 Check"
        )

    # --------------------------------------------------------
    # 9.2 - HTTP 404 UNDER LOAD
    # --------------------------------------------------------

    @task(2)
    def test_http_404(self):

        self.check_valid_page(
            "/about/",
            "9.2 About Page - HTTP 404 Check"
        )

    # --------------------------------------------------------
    # 9.3 - HTTP 403 UNDER LOAD
    # --------------------------------------------------------

    @task(2)
    def test_http_403(self):

        self.check_valid_page(
            "/jobs/",
            "9.3 Career Page - HTTP 403 Check"
        )

    # --------------------------------------------------------
    # 9.4 - REQUEST TIMEOUT
    # --------------------------------------------------------

    @task(2)
    def test_request_timeout(self):

        self.check_valid_page(
            "/contact/",
            "9.4 Contact Page - Timeout Check"
        )

    # --------------------------------------------------------
    # 9.5 - CONNECTION FAILURE
    # --------------------------------------------------------

    @task(1)
    def test_connection(self):

        self.check_valid_page(
            "/",
            "9.5 Homepage - Connection Check"
        )

    # --------------------------------------------------------
    # COMMON VALID PAGE CHECK
    # --------------------------------------------------------

    def check_valid_page(self, path, test_name):

        try:

            with self.client.get(
                path,
                name=test_name,
                timeout=REQUEST_TIMEOUT,
                catch_response=True,
            ) as response:

                if response.status_code == 200:

                    response.success()

                else:

                    response.failure(
                        f"Unexpected HTTP {response.status_code}"
                    )

        except Exception as error:

            # Locust records request exceptions such as
            # timeouts and connection failures.
            print(f"{test_name}: {error}")
