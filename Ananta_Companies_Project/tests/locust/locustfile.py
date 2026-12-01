
import os
import random
import re
from html import unescape
from urllib.parse import urljoin, urlsplit

from locust import HttpUser, task, between


# ============================================================
# CONFIGURATION
# ============================================================

REQUEST_TIMEOUT = 20

# Dynamic database record IDs (optional).
JOB_ID = os.getenv("LOCUST_JOB_ID")
APPLICATION_ID = os.getenv("LOCUST_APPLICATION_ID")
NEWS_ID = os.getenv("LOCUST_NEWS_ID")
RECOGNITION_ID = os.getenv("LOCUST_RECOGNITION_ID")
ACTIVITY_ID = os.getenv("LOCUST_ACTIVITY_ID")

# Admin credentials (optional).
# Never hard-code your real password here.
ADMIN_USERNAME = os.getenv("LOCUST_ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("LOCUST_ADMIN_PASSWORD")

ADMIN_BASE = "/control-ajan/any-routes/"


# ============================================================
# PUBLIC PAGES
# ============================================================

PUBLIC_PAGES = [

    ("/recognition/", "Public - Recognition"),
    ("/clients/", "Public - Clients"),
    ("/jeans/", "Public - Jeans"),
    ("/shorts/", "Public - Shorts"),
    ("/kids/", "Public - Kids"),
    ("/directors/", "Public - Directors"),
    ("/activities/", "Public - Activities"),
    ("/csr/", "Public - CSR"),
    ("/machines/", "Public - Machines"),

    # Compliance pages
    ("/environment/", "Compliance - Environment"),
    ("/social/", "Compliance - Social"),
    ("/safety/", "Compliance - Safety"),

    # Other public pages
    ("/glance/", "Public - At a Glance"),
    ("/news/", "Public - News"),
]


# Dynamic public job routes require a real job ID.
if JOB_ID and JOB_ID.isdigit():

    PUBLIC_PAGES.extend([

        (
            f"/jobs/{JOB_ID}/",
            "Career - Job Detail",
        ),

        (
            f"/jobs/{JOB_ID}/apply/",
            "Career - Job Application Form",
        ),

    ])


# ============================================================
# COMPANY DETAIL PAGES
# ============================================================

COMPANY_PAGES = [

    (
        "/ananta_garments/",
        "1.6 - Ananta Garments",
    ),

    (
        "/ananta_sportswear/",
        "1.6 - Ananta Sportswear",
    ),

    (
        "/ananta_jeanswear/",
        "1.6 - Ananta Jeanswear",
    ),

    (
        "/abm_fashions/",
        "1.6 - ABM Fashions",
    ),

    (
        "/paradise_washing/",
        "1.6 - Paradise Washing",
    ),

    (
        "/ananta_overseas/",
        "1.6 - Ananta Overseas",
    ),

]


# ============================================================
# SAFE ADMIN GET PAGES
# ============================================================

def build_admin_pages():

    pages = [

        (
            ADMIN_BASE + "dashboard/",
            "Admin - Dashboard",
        ),

        (
            ADMIN_BASE + "jobs/",
            "Admin - Job List",
        ),

        (
            ADMIN_BASE + "jobs/add/",
            "Admin - Add Job Form",
        ),

        (
            ADMIN_BASE + "applications/",
            "Admin - Applications List",
        ),

        (
            ADMIN_BASE + "news/",
            "Admin - News List",
        ),

        (
            ADMIN_BASE + "news/add/",
            "Admin - Add News Form",
        ),

        (
            ADMIN_BASE + "recognition/",
            "Admin - Recognition List",
        ),

        (
            ADMIN_BASE + "recognition/add/",
            "Admin - Add Recognition Form",
        ),

        (
            ADMIN_BASE + "activities/",
            "Admin - Activities List",
        ),

        (
            ADMIN_BASE + "activities/add/",
            "Admin - Add Activity Form",
        ),

    ]

    # Dynamic admin pages require real record IDs.

    if JOB_ID and JOB_ID.isdigit():

        pages.append((

            ADMIN_BASE + f"jobs/{JOB_ID}/edit/",
            "Admin - Edit Job",

        ))

    if APPLICATION_ID and APPLICATION_ID.isdigit():

        pages.append((

            ADMIN_BASE + f"applications/{APPLICATION_ID}/",
            "Admin - Application Detail",

        ))

    if NEWS_ID and NEWS_ID.isdigit():

        pages.append((

            ADMIN_BASE + f"news/{NEWS_ID}/edit/",
            "Admin - Edit News",

        ))

    if RECOGNITION_ID and RECOGNITION_ID.isdigit():

        pages.append((

            ADMIN_BASE + f"recognition/{RECOGNITION_ID}/edit/",
            "Admin - Edit Recognition",

        ))

    if ACTIVITY_ID and ACTIVITY_ID.isdigit():

        pages.append((

            ADMIN_BASE + f"activities/{ACTIVITY_ID}/edit/",
            "Admin - Edit Activity",

        ))

    return pages


# ============================================================
# LOCUST USER
# ============================================================

class AnantaWebsiteUser(HttpUser):

    wait_time = between(1, 3)

    REQUEST_TIMEOUT = REQUEST_TIMEOUT

    # --------------------------------------------------------
    # ADMIN LOGIN
    # --------------------------------------------------------

    def on_start(self):

        """Log in to the custom admin area when credentials exist."""

        self.admin_authenticated = False

        if not ADMIN_USERNAME or not ADMIN_PASSWORD:
            return

        login_url = ADMIN_BASE + "admin_login/"

        # First GET obtains the Django CSRF cookie.

        with self.client.get(
            login_url,
            name="Admin - Login Page",
            timeout=self.REQUEST_TIMEOUT,
            catch_response=True,
        ) as response:

            if response.status_code != 200:

                response.failure(
                    f"Admin login page returned HTTP "
                    f"{response.status_code}"
                )

                return

            response.success()

        csrf_token = self.client.cookies.get("csrftoken")

        if not csrf_token:
            return

        # Assumes login form fields are username and password.
        # Verify these names in your actual login template.

        login_data = {
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD,
            "csrfmiddlewaretoken": csrf_token,
        }

        with self.client.post(
            login_url,
            data=login_data,
            headers={
                "Referer": urljoin(self.host, login_url),
                "X-CSRFToken": csrf_token,
            },
            name="Admin - Login Submission",
            timeout=self.REQUEST_TIMEOUT,
            allow_redirects=False,
            catch_response=True,
        ) as response:

            if response.status_code in (302, 303):

                self.admin_authenticated = True
                response.success()

            else:

                response.failure(
                    "Admin login did not redirect after submission. "
                    f"HTTP {response.status_code}. "
                    "Check login field names and authentication logic."
                )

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

    # ========================================================
    # 1.1 HOMEPAGE
    # ========================================================

    @task(5)
    def homepage(self):

        self.check_page(
            "/",
            "1.1 - Homepage"
        )

    # ========================================================
    # 1.2 ABOUT PAGE
    # ========================================================

    @task(2)
    def about_page(self):

        self.check_page(
            "/about/",
            "1.2 - About Page"
        )

    # ========================================================
    # 1.3 BUSINESS PAGE
    # ========================================================

    @task(2)
    def business_page(self):

        self.check_page(
            "/sub-business/",
            "1.3 - Business Page"
        )

    # ========================================================
    # 1.4 CAREER PAGE
    # ========================================================

    @task(2)
    def career_page(self):

        self.check_page(
            "/jobs/",
            "1.4 - Career Page"
        )

    # ========================================================
    # 1.5 CONTACT PAGE
    # ========================================================

    @task(2)
    def contact_page(self):

        self.check_page(
            "/contact/",
            "1.5 - Contact Page"
        )

    # ========================================================
    # 1.6 COMPANY DETAIL PAGES
    # ========================================================

    @task(3)
    def company_detail_pages(self):

        # Test all six company pages during each execution.

        for path, page_name in COMPANY_PAGES:

            self.check_page(
                path,
                page_name
            )

    # ========================================================
    # OTHER PUBLIC PAGES
    # ========================================================

    @task(1)
    def other_public_pages(self):

        path, page_name = random.choice(PUBLIC_PAGES)

        self.check_page(
            path,
            page_name
        )

    # ========================================================
    # ADMIN LOGIN PAGE
    # ========================================================

    @task(1)
    def admin_login_page(self):

        self.check_page(
            ADMIN_BASE + "admin_login/",
            "Admin - Login Page"
        )

    # ========================================================
    # SAFE ADMIN GET PAGES
    # ========================================================

    @task(1)
    def admin_pages(self):

        # Do not request private pages without successful login.

        if not self.admin_authenticated:
            return

        admin_pages = build_admin_pages()

        path, page_name = random.choice(admin_pages)

        self.check_page(
            path,
            page_name
        )

    # ========================================================
    # 1.7 STATIC RESOURCE PERFORMANCE
    # ========================================================

    @task(1)
    def static_resources(self):

        homepage_url = self.host.rstrip("/") + "/"

        base_host = urlsplit(homepage_url).netloc

        # Fetch homepage to discover CSS, JS, images and fonts.

        with self.client.get(
            "/",
            name="1.7 - Asset Discovery",
            timeout=self.REQUEST_TIMEOUT,
            catch_response=True,
        ) as page:

            if page.status_code != 200:

                page.failure(
                    "Asset discovery returned HTTP "
                    f"{page.status_code}"
                )

                return

            page.success()

            html = page.text

        # Extract href and src attributes.
        # Correct regex pattern.

        asset_paths = re.findall(
            r"""(?:src|href)\s*=\s*["']([^"']+)["']""",
            html,
            flags=re.IGNORECASE,
        )

        allowed_extensions = {

            ".css": "CSS",
            ".js": "JavaScript",

            ".png": "Images",
            ".jpg": "Images",
            ".jpeg": "Images",
            ".webp": "Images",
            ".svg": "Images",
            ".gif": "Images",
            ".ico": "Images",

            ".woff": "Fonts",
            ".woff2": "Fonts",
            ".ttf": "Fonts",

        }

        discovered_assets = []

        seen = set()

        for raw_path in asset_paths:

            raw_path = unescape(raw_path.strip())

            if not raw_path:
                continue

            if raw_path.startswith(
                ("#", "data:", "javascript:", "mailto:")
            ):
                continue

            asset_url = urljoin(
                homepage_url,
                raw_path
            )

            parsed_url = urlsplit(asset_url)

            # Do not send requests to external CDN domains.

            if parsed_url.netloc != base_host:
                continue

            extension = next(
                (
                    ext
                    for ext in allowed_extensions
                    if parsed_url.path.lower().endswith(ext)
                ),
                None,
            )

            if not extension:
                continue

            if asset_url in seen:
                continue

            seen.add(asset_url)

            resource_type = allowed_extensions[extension]

            asset_request_path = parsed_url.path

            if parsed_url.query:

                asset_request_path += "?" + parsed_url.query

            discovered_assets.append(
                (asset_request_path, resource_type)
            )

        # Request every unique matching asset.

        for asset_path, resource_type in discovered_assets:

            with self.client.get(
                asset_path,
                name=f"1.7 - Static {resource_type}",
                timeout=self.REQUEST_TIMEOUT,
                catch_response=True,
            ) as response:

                if response.status_code == 200:

                    response.success()

                else:

                    response.failure(
                        f"Static resource returned HTTP "
                        f"{response.status_code}"
                    )
