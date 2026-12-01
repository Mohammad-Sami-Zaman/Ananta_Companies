
from locust import HttpUser, task, between


# ============================================================
# CONFIGURATION
# ============================================================

REQUEST_TIMEOUT = 20


# ============================================================
# HOMEPAGE LOAD TEST
# ============================================================

class AnantaHomepageLoadUser(HttpUser):

    # Each user waits 1–3 seconds between requests.
    wait_time = between(1, 3)

    REQUEST_TIMEOUT = REQUEST_TIMEOUT

    @task
    def repeated_homepage_requests(self):

        with self.client.get(
            "/",
            name="Repeated Homepage Requests",
            timeout=self.REQUEST_TIMEOUT,
            catch_response=True,
        ) as response:

            if response.status_code == 200:

                response.success()

            else:

                response.failure(
                    "Homepage returned HTTP "
                    f"{response.status_code}"
                )
