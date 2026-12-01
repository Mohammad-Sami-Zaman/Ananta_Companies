
import random

from locust import HttpUser, task, between


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"

REQUEST_TIMEOUT = 20


# ============================================================
# PUBLIC WEBSITE PAGES
# ============================================================

MIXED_PAGES = [

    ("/about/", "About Page"),
    ("/sub-business/", "Business Page"),
    ("/jobs/", "Career Page"),
    ("/contact/", "Contact Page"),

    ("/recognition/", "Recognition Page"),
    ("/clients/", "Clients Page"),
    ("/jeans/", "Jeans Page"),
    ("/shorts/", "Shorts Page"),
    ("/kids/", "Kids Page"),
    ("/directors/", "Directors Page"),
    ("/activities/", "Activities Page"),
    ("/csr/", "CSR Page"),
    ("/machines/", "Machines Page"),

    ("/ananta_garments/", "Ananta Garments"),
    ("/ananta_sportswear/", "Ananta Sportswear"),
    ("/ananta_jeanswear/", "Ananta Jeanswear"),
    ("/abm_fashions/", "ABM Fashions"),
    ("/paradise_washing/", "Paradise Washing"),
    ("/ananta_overseas/", "Ananta Overseas"),

    ("/environment/", "Environment Page"),
    ("/social/", "Social Page"),
    ("/safety/", "Safety Page"),
    ("/glance/", "At a Glance"),
    ("/news/", "News Page"),

]


# ============================================================
# LOCUST USER
# ============================================================

class AnantaMixedLoadUser(HttpUser):

    # Base URL of the Ananta Companies website.
    host = BASE_URL

    # Each virtual user waits 1–3 seconds between tasks.
    wait_time = between(1, 3)

    # --------------------------------------------------------
    # COMMON GET REQUEST HANDLER
    # --------------------------------------------------------

    def check_page(self, path, page_name):

        with self.client.get(
            path,
            name=page_name,
            timeout=REQUEST_TIMEOUT,
            catch_response=True,
            allow_redirects=False,
        ) as response:

            # Successful response
            if response.status_code == 200:

                response.success()

            # Unexpected redirect
            elif 300 <= response.status_code < 400:

                response.failure(
                    f"{page_name} returned unexpected redirect "
                    f"HTTP {response.status_code}"
                )

            # Client or server error
            else:

                response.failure(
                    f"{page_name} returned HTTP "
                    f"{response.status_code}"
                )

    # --------------------------------------------------------
    # HOMEPAGE
    # --------------------------------------------------------

    @task(5)
    def homepage(self):

        self.check_page(
            "/",
            "Homepage"
        )

    # --------------------------------------------------------
    # MAIN PUBLIC PAGES
    # --------------------------------------------------------

    @task(2)
    def about_page(self):

        self.check_page(
            "/about/",
            "About Page"
        )

    @task(2)
    def business_page(self):

        self.check_page(
            "/sub-business/",
            "Business Page"
        )

    @task(2)
    def career_page(self):

        self.check_page(
            "/jobs/",
            "Career Page"
        )

    @task(2)
    def contact_page(self):

        self.check_page(
            "/contact/",
            "Contact Page"
        )

    # --------------------------------------------------------
    # OTHER PUBLIC PAGES
    # --------------------------------------------------------

    @task(5)
    def other_public_pages(self):

        path, page_name = random.choice(MIXED_PAGES)

        self.check_page(
            path,
            page_name
        )
