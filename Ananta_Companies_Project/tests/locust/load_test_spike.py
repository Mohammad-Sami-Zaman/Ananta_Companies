
import random
import math

from locust import HttpUser, task, between, LoadTestShape


# ============================================================
# SPIKE TEST CONFIGURATION
# ============================================================

# Change these two values before each test.

BASE_USERS = 50
SPIKE_USERS = 1000


# Duration of each testing stage (seconds).

BASELINE_DURATION = 60
SPIKE_RAMP_DURATION = 10
SPIKE_HOLD_DURATION = 60
DECREASE_DURATION = 10
RECOVERY_DURATION = 60


# Calculate spawn rate for approximately 10-second
# ramp-up and ramp-down periods.

SPIKE_SPAWN_RATE = max(
    1,
    math.ceil(
        (SPIKE_USERS - BASE_USERS) / SPIKE_RAMP_DURATION
    )
)


# ============================================================
# SPIKE TEST LOAD SHAPE
# ============================================================

class AnantaSpikeTestShape(LoadTestShape):

    stages = [

        # ----------------------------------------------------
        # Stage 1: Normal traffic
        # 50 users for 60 seconds
        # ----------------------------------------------------

        {
            "duration": BASELINE_DURATION,
            "users": BASE_USERS,
            "spawn_rate": 5,
        },


        # ----------------------------------------------------
        # Stage 2: Sudden traffic increase
        # 50 -> 1000 users over approximately 10 seconds
        # ----------------------------------------------------

        {
            "duration": (
                BASELINE_DURATION
                + SPIKE_RAMP_DURATION
            ),
            "users": SPIKE_USERS,
            "spawn_rate": SPIKE_SPAWN_RATE,
        },


        # ----------------------------------------------------
        # Stage 3: Maintain peak traffic
        # 1000 users for 60 seconds
        # ----------------------------------------------------

        {
            "duration": (
                BASELINE_DURATION
                + SPIKE_RAMP_DURATION
                + SPIKE_HOLD_DURATION
            ),
            "users": SPIKE_USERS,
            "spawn_rate": SPIKE_SPAWN_RATE,
        },


        # ----------------------------------------------------
        # Stage 4: Traffic decreases
        # 1000 -> 50 users over approximately 10 seconds
        # ----------------------------------------------------

        {
            "duration": (
                BASELINE_DURATION
                + SPIKE_RAMP_DURATION
                + SPIKE_HOLD_DURATION
                + DECREASE_DURATION
            ),
            "users": BASE_USERS,
            "spawn_rate": SPIKE_SPAWN_RATE,
        },


        # ----------------------------------------------------
        # Stage 5: Recovery observation
        # Maintain 50 users for 60 seconds
        # ----------------------------------------------------

        {
            "duration": (
                BASELINE_DURATION
                + SPIKE_RAMP_DURATION
                + SPIKE_HOLD_DURATION
                + DECREASE_DURATION
                + RECOVERY_DURATION
            ),
            "users": BASE_USERS,
            "spawn_rate": 5,
        },

    ]


    def tick(self):

        run_time = self.get_run_time()

        for stage in self.stages:

            if run_time < stage["duration"]:

                return (
                    stage["users"],
                    stage["spawn_rate"],
                )

        # Stop the test after all stages are completed.

        return None


# ============================================================
# REQUEST CONFIGURATION
# ============================================================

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

    # Each virtual user waits 1–3 seconds between tasks.

    wait_time = between(1, 3)

    REQUEST_TIMEOUT = REQUEST_TIMEOUT


    # --------------------------------------------------------
    # COMMON GET REQUEST HANDLER
    # --------------------------------------------------------

    def check_page(self, path, page_name):

        with self.client.get(
            path,
            name=page_name,
            timeout=self.REQUEST_TIMEOUT,
            catch_response=True,

        ) as response:

            if response.status_code == 200:

                response.success()

            else:

                response.failure(
                    f"{page_name} returned HTTP "
                    f"{response.status_code}"
                )


    # --------------------------------------------------------
    # MIXED PAGE ACCESS
    # --------------------------------------------------------

    @task(5)
    def homepage(self):

        self.check_page(
            "/",
            "Homepage"
        )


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


    @task(5)
    def other_public_pages(self):

        path, page_name = random.choice(MIXED_PAGES)

        self.check_page(
            path,
            page_name
        )
