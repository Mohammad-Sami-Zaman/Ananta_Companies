
import os
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

from locust import HttpUser, task, between
from locust.exception import StopUser


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = os.getenv(
    "ANANTA_BASE_URL",
    "http://192.168.18.103:8000"
)

JOBS_PATH = "/jobs/"

ADMIN_LOGIN_PATH = "/control-ajan/any-routes/admin_login/"
APPLICATION_LIST_PATH = "/control-ajan/any-routes/applications/"

# Select which test to run.
# Both default to false, so you must explicitly enable one.

ENABLE_JOB_LISTING = (
    os.getenv("TEST_JOB_LISTING", "false").strip().lower() == "true"
)

ENABLE_APPLICATION_LISTING = (
    os.getenv("TEST_APPLICATION_LISTING", "false").strip().lower() == "true"
)

ADMIN_USERNAME = os.getenv("ANANTA_ADMIN_USERNAME", "")
ADMIN_PASSWORD = os.getenv("ANANTA_ADMIN_PASSWORD", "")

REQUEST_TIMEOUT = 30


# ============================================================
# TEST MODE VALIDATION
# ============================================================

if ENABLE_JOB_LISTING and ENABLE_APPLICATION_LISTING:
    raise ValueError(
        "Enable only one test mode at a time. "
        "Set either TEST_JOB_LISTING=true or "
        "TEST_APPLICATION_LISTING=true."
    )

if not ENABLE_JOB_LISTING and not ENABLE_APPLICATION_LISTING:
    raise ValueError(
        "No test mode selected. Set TEST_JOB_LISTING=true "
        "or TEST_APPLICATION_LISTING=true."
    )

if ENABLE_APPLICATION_LISTING:
    if not ADMIN_USERNAME or not ADMIN_PASSWORD:
        raise ValueError(
            "Admin credentials are required for application listing tests. "
            "Set ANANTA_ADMIN_USERNAME and ANANTA_ADMIN_PASSWORD."
        )


# ============================================================
# HTML FORM PARSER
# Finds login forms and their hidden fields, including CSRF.
# ============================================================

class FormParser(HTMLParser):

    def __init__(self):
        super().__init__()

        self.forms = []
        self.current_form = None

    def handle_starttag(self, tag, attrs):

        attrs = dict(attrs)

        if tag == "form":

            self.current_form = {
                "action": attrs.get("action", ""),
                "method": attrs.get("method", "get").lower(),
                "inputs": []
            }

        elif tag == "input" and self.current_form is not None:

            self.current_form["inputs"].append({
                "name": attrs.get("name", ""),
                "type": attrs.get("type", "text").lower(),
                "value": attrs.get("value", "")
            })

    def handle_endtag(self, tag):

        if tag == "form" and self.current_form is not None:

            self.forms.append(self.current_form)
            self.current_form = None


def find_login_form(html):

    parser = FormParser()
    parser.feed(html)

    for form in parser.forms:

        input_names = [
            item["name"].lower()
            for item in form["inputs"]
        ]

        has_username = (
            "username" in input_names
            or "email" in input_names
        )

        has_password = "password" in input_names

        if has_username and has_password:
            return form

    return None


# ============================================================
# LOCUST USER
# ============================================================

class AnantaWebsiteUser(HttpUser):

    wait_time = between(1, 3)

    host = BASE_URL

    def on_start(self):

        # Admin login is required only for application listing.
        if ENABLE_APPLICATION_LISTING:
            self.admin_login()

    # --------------------------------------------------------
    # ADMIN LOGIN
    # --------------------------------------------------------

    def admin_login(self):

        # Step 1: Open the admin login page.
        with self.client.get(
            ADMIN_LOGIN_PATH,
            name="Admin login page",
            timeout=REQUEST_TIMEOUT,
            catch_response=True
        ) as response:

            if response.status_code != 200:
                response.failure(
                    f"Admin login page returned HTTP "
                    f"{response.status_code}"
                )
                raise StopUser()

            login_form = find_login_form(response.text)

            if login_form is None:
                response.failure(
                    "Could not find the admin username/password form."
                )
                raise StopUser()

            response.success()

        # Step 2: Prepare form submission.
        login_url = urljoin(
            BASE_URL.rstrip("/") + "/",
            login_form["action"] or ADMIN_LOGIN_PATH
        )

        login_data = {}

        for item in login_form["inputs"]:

            if item["name"]:
                login_data[item["name"]] = item["value"]

        # Identify the actual username and password field names.
        username_field = None
        password_field = None

        for item in login_form["inputs"]:

            field_name = item["name"].lower()

            if field_name in ("username", "email"):
                username_field = item["name"]

            elif field_name == "password":
                password_field = item["name"]

        if not username_field or not password_field:
            raise StopUser()

        login_data[username_field] = ADMIN_USERNAME
        login_data[password_field] = ADMIN_PASSWORD

        # Step 3: Submit the login form.
        with self.client.post(
            login_url,
            data=login_data,
            name="Admin login submission",
            timeout=REQUEST_TIMEOUT,
            catch_response=True,
            allow_redirects=True
        ) as response:

            if response.status_code >= 400:
                response.failure(
                    f"Admin login submission returned HTTP "
                    f"{response.status_code}"
                )
                raise StopUser()

            # If Django redirects back to the login page,
            # the credentials may have been rejected.
            final_path = urlsplit(response.url).path

            if final_path.rstrip("/") == ADMIN_LOGIN_PATH.rstrip("/"):
                response.failure(
                    "Login appears unsuccessful: redirected to login page."
                )
                raise StopUser()

            # Also detect a login form returned after submission.
            if find_login_form(response.text) is not None:
                response.failure(
                    "Login form is still displayed. Check admin credentials."
                )
                raise StopUser()

            response.success()

    # --------------------------------------------------------
    # SELECTED LISTING TEST
    # Only the selected endpoint is requested repeatedly.
    # --------------------------------------------------------

    @task
    def test_selected_listing(self):

        # Mode 1: Public job listing test (7.1–7.3).
        if ENABLE_JOB_LISTING:

            with self.client.get(
                JOBS_PATH,
                name="7.1-7.3 Job listing",
                timeout=REQUEST_TIMEOUT,
                catch_response=True
            ) as response:

                if response.status_code != 200:
                    response.failure(
                        f"Job listing returned HTTP "
                        f"{response.status_code}"
                    )
                else:
                    response.success()

        # Mode 2: Admin application listing test (7.4–7.6).
        elif ENABLE_APPLICATION_LISTING:

            with self.client.get(
                APPLICATION_LIST_PATH,
                name="7.4-7.6 Application listing",
                timeout=REQUEST_TIMEOUT,
                catch_response=True,
                allow_redirects=True
            ) as response:

                final_path = urlsplit(response.url).path

                if final_path.rstrip("/") == ADMIN_LOGIN_PATH.rstrip("/"):
                    response.failure(
                        "Application listing redirected to admin login. "
                        "The admin session may not be authenticated."
                    )

                elif response.status_code != 200:
                    response.failure(
                        f"Application listing returned HTTP "
                        f"{response.status_code}"
                    )

                else:
                    response.success()
