
import random
import uuid

from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

from locust import HttpUser, task, between, LoadTestShape


# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_URL = "http://192.168.18.103:8000"

# Replace 2 with the ID of an existing test vacancy.
TEST_JOB_ID = 2

# Django URL patterns:
# /jobs/<job_id>/
# /jobs/<job_id>/apply/

JOB_DETAIL_PATH = f"/jobs/{TEST_JOB_ID}/"
APPLICATION_FORM_PATH = f"/jobs/{TEST_JOB_ID}/apply/"

REQUEST_TIMEOUT = 20

WAIT_MIN = 1
WAIT_MAX = 3

# Concurrency test settings
TOTAL_USERS = 50
SPAWN_RATE = 10
TEST_DURATION = 120  # 2 minutes


# ============================================================
# 2. APPLICATION SUBMISSION CONFIGURATION
# ============================================================

ENABLE_APPLICATION_SUBMISSIONS = True

# These names match your JobApplicationForm fields.
APPLICATION_FORM_DATA = {
    "name": "Locust Test Applicant",
    "phone": "01000000000",
    "address": "Dhaka, Bangladesh",
    "cover_letter": "Automated concurrency test.",
}

# Your Django form requires a CV upload.
CV_FILENAME = "locust_test_cv.pdf"

# Success message from your apply_job() Django view.
APPLICATION_SUCCESS_TEXT = (
    "Your application has been submitted successfully."
)

# Duplicate message from your apply_job() Django view.
APPLICATION_DUPLICATE_TEXT = (
    "You have already applied for this job."
)

# Common validation indicators.
APPLICATION_ERROR_MARKERS = [
    "this field is required",
    "please correct the error",
    "please correct the errors",
    "invalid email",
    "invalid pdf",
    "invalid doc",
    "invalid docx",
    "only pdf, doc and docx",
    "phone number must contain digits only",
    "full name is required",
    "please upload your cv",
    "cv file size must not exceed",
]


# ============================================================
# 3. GENERATE A VALID DUMMY PDF
# ============================================================

def make_test_pdf():

    content = (
        b"BT /F1 12 Tf 30 100 Td "
        b"(Locust automated test CV - dummy applicant) Tj ET"
    )

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",

        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",

        (
            b"<< /Type /Page /Parent 2 0 R "
            b"/MediaBox [0 0 300 144] "
            b"/Resources << /Font << /F1 4 0 R >> >> "
            b"/Contents 5 0 R >>"
        ),

        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",

        (
            b"<< /Length "
            + str(len(content)).encode()
            + b" >>\nstream\n"
            + content
            + b"\nendstream"
        ),
    ]

    pdf = bytearray(b"%PDF-1.4\n")

    offsets = [0]

    for index, obj in enumerate(objects, start=1):

        offsets.append(len(pdf))

        pdf.extend(
            f"{index} 0 obj\n".encode()
        )

        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_position = len(pdf)

    pdf.extend(
        f"xref\n0 {len(offsets)}\n".encode()
    )

    pdf.extend(b"0000000000 65535 f \n")

    for offset in offsets[1:]:

        pdf.extend(
            f"{offset:010d} 00000 n \n".encode()
        )

    pdf.extend(
        (
            f"trailer\n"
            f"<< /Size {len(offsets)} /Root 1 0 R >>\n"
            f"startxref\n"
            f"{xref_position}\n"
            f"%%EOF"
        ).encode()
    )

    return bytes(pdf)


# ============================================================
# 4. APPLICATION FORM HTML PARSER
# ============================================================

class ApplicationFormParser(HTMLParser):

    def __init__(self):

        super().__init__()

        self.forms = []
        self.current_form = None

    def handle_starttag(self, tag, attrs):

        attrs = dict(attrs)

        # Start collecting a form.
        if tag == "form":

            # Avoid replacing an unfinished form if HTML is malformed.
            if self.current_form is not None:
                self.forms.append(self.current_form)

            self.current_form = {
                "action": attrs.get("action", ""),
                "method": attrs.get("method", "get").lower(),
                "enctype": attrs.get("enctype", ""),
                "hidden_fields": {},
                "field_names": set(),
            }

        elif tag == "input" and self.current_form is not None:

            name = attrs.get("name")
            input_type = attrs.get("type", "").lower()
            value = attrs.get("value", "")

            if name:

                self.current_form["field_names"].add(name)

                if input_type == "hidden":

                    self.current_form["hidden_fields"][name] = value

        elif tag == "textarea" and self.current_form is not None:

            name = attrs.get("name")

            if name:
                self.current_form["field_names"].add(name)

        elif tag == "select" and self.current_form is not None:

            name = attrs.get("name")

            if name:
                self.current_form["field_names"].add(name)

    def handle_endtag(self, tag):

        if tag == "form" and self.current_form is not None:

            self.forms.append(self.current_form)
            self.current_form = None

    def get_application_form(self):

        # Include an unfinished form if the HTML is malformed.
        if self.current_form is not None:
            self.forms.append(self.current_form)
            self.current_form = None

        # Find the form containing the expected application fields.
        for form in self.forms:

            field_names = form["field_names"]

            if (
                form["method"] == "post"
                and "email" in field_names
                and "cv" in field_names
            ):

                return form

        return None


# ============================================================
# 5. URL VALIDATION
# ============================================================

def is_internal_url(url):

    parsed = urlsplit(url)
    base = urlsplit(BASE_URL)

    if not parsed.netloc:
        return True

    return (
        parsed.scheme == base.scheme
        and parsed.netloc == base.netloc
    )


# ============================================================
# 6. MIXED BROWSING PAGES
# ============================================================

MIXED_PAGES = [
    "/",
    "/about/",
    "/jobs/",
    "/contact/",
    "/recognition/",
    "/clients/",
    "/csr/",
    "/news/",
    "/ananta_garments/",
    "/ananta_sportswear/",
    "/ananta_jeanswear/",
    "/paradise_washing/",
]


# ============================================================
# 7. LOCUST VIRTUAL USER
# ============================================================

class AnantaConcurrencyUser(HttpUser):

    host = BASE_URL

    wait_time = between(
        WAIT_MIN,
        WAIT_MAX
    )

    # --------------------------------------------------------
    # INITIALIZE EACH VIRTUAL USER
    # --------------------------------------------------------

    def on_start(self):

        self.application_submitted = False

        # Unique email for every virtual user.
        # Prevents the same email from being reused.
        self.test_email = (
            f"locust-{uuid.uuid4().hex}@example.com"
        )

    # ========================================================
    # COMMON GET REQUEST FUNCTION
    # ========================================================

    def request_page(self, path, request_name):

        with self.client.get(
            path,
            name=request_name,
            timeout=REQUEST_TIMEOUT,
            catch_response=True,
            allow_redirects=True,

        ) as response:

            if not is_internal_url(response.url):

                response.failure(
                    "Unexpected external redirect"
                )

            elif response.status_code != 200:

                response.failure(
                    f"HTTP {response.status_code}"
                )

            else:

                response.success()

    # ========================================================
    # 6.1 SIMULTANEOUS HOMEPAGE REQUESTS
    # ========================================================

    @task(3)
    def homepage_requests(self):

        self.request_page(
            "/",
            "6.1 Homepage"
        )

    # ========================================================
    # 6.2 SIMULTANEOUS CAREER PAGE REQUESTS
    # ========================================================

    @task(3)
    def career_page_requests(self):

        self.request_page(
            "/jobs/",
            "6.2 Career page"
        )

    # ========================================================
    # 6.3 SIMULTANEOUS SAME JOB DETAIL REQUESTS
    # ========================================================

    @task(3)
    def job_detail_requests(self):

        self.request_page(
            JOB_DETAIL_PATH,
            "6.3 Same job detail"
        )

    # ========================================================
    # 6.4 SIMULTANEOUS APPLICATION SUBMISSIONS
    # ========================================================

    @task(1)
    def application_submissions(self):

        if self.application_submitted:
            return

        if not ENABLE_APPLICATION_SUBMISSIONS:
            return

        # ----------------------------------------------------
        # STEP 1: OPEN APPLICATION FORM
        # ----------------------------------------------------

        with self.client.get(
            APPLICATION_FORM_PATH,
            name="6.4 Open application form",
            timeout=REQUEST_TIMEOUT,
            catch_response=True,
            allow_redirects=True,

        ) as response:

            if response.status_code != 200:

                response.failure(
                    f"Application form HTTP {response.status_code}"
                )

                return

            # Parse the application form.
            parser = ApplicationFormParser()
            parser.feed(response.text)

            application_form = parser.get_application_form()

            if application_form is None:

                response.failure(
                    "Application form with email and CV fields not found"
                )

                return

            if application_form["method"] != "post":

                response.failure(
                    "Application form method is not POST"
                )

                return

            # Resolve form action.
            form_url = urljoin(
                response.url,
                application_form["action"]
            )

            if not is_internal_url(form_url):

                response.failure(
                    "External form action rejected"
                )

                return

            # Check required field names.
            required_fields = {
                "name",
                "email",
                "phone",
                "address",
                "cover_letter",
                "cv",
            }

            missing_fields = (
                required_fields
                - application_form["field_names"]
            )

            if missing_fields:

                response.failure(
                    "Missing application fields: "
                    + ", ".join(sorted(missing_fields))
                )

                return

            # Copy hidden inputs, including CSRF token.
            form_data = dict(
                application_form["hidden_fields"]
            )

            # Add applicant text data.
            form_data.update(
                APPLICATION_FORM_DATA
            )

            # Unique email for this virtual user.
            form_data["email"] = self.test_email

            response.success()

        # ----------------------------------------------------
        # STEP 2: GENERATE TEST CV
        # ----------------------------------------------------

        cv_content = make_test_pdf()

        files = {
            "cv": (
                CV_FILENAME,
                cv_content,
                "application/pdf",
            )
        }

        # ----------------------------------------------------
        # STEP 3: SUBMIT APPLICATION
        # ----------------------------------------------------

        self.application_submitted = True

        with self.client.post(
            form_url,
            data=form_data,
            files=files,
            name="6.4 Submit application",
            timeout=REQUEST_TIMEOUT,
            catch_response=True,
            allow_redirects=False,

        ) as response:

            # -----------------------------------------------
            # EXPECTED DJANGO REDIRECT
            # -----------------------------------------------

            if response.status_code in (301, 302, 303):

                location = response.headers.get(
                    "Location",
                    ""
                )

                if not location:

                    response.failure(
                        "Redirect response has no Location header"
                    )

                    return

                redirect_url = urljoin(
                    response.url,
                    location
                )

                if not is_internal_url(redirect_url):

                    response.failure(
                        "Application redirected outside the website"
                    )

                    return

                # -------------------------------------------
                # STEP 4: FOLLOW REDIRECT
                # -------------------------------------------

                with self.client.get(
                    redirect_url,
                    name="6.4 Verify application result",
                    timeout=REQUEST_TIMEOUT,
                    catch_response=True,
                    allow_redirects=True,

                ) as verification:

                    if verification.status_code != 200:

                        verification.failure(
                            "Redirect destination returned HTTP "
                            + str(verification.status_code)
                        )

                        response.failure(
                            "Could not verify application redirect"
                        )

                    else:

                        result_text = verification.text.lower()

                        # Check for duplicate-application message.
                        if (
                            APPLICATION_DUPLICATE_TEXT.lower()
                            in result_text
                        ):

                            response.failure(
                                "Duplicate application rejected"
                            )

                            verification.success()

                        # Check for Django success message.
                        elif (
                            APPLICATION_SUCCESS_TEXT.lower()
                            in result_text
                        ):

                            response.success()
                            verification.success()

                        else:

                            # An internal redirect and HTTP 200
                            # confirm that the POST was accepted
                            # by the view, but do not independently
                            # prove that a database record was saved.
                            response.success()
                            verification.success()

            # -----------------------------------------------
            # FORM RETURNED WITH VALIDATION ERRORS
            # -----------------------------------------------

            elif response.status_code == 200:

                response_text = response.text.lower()

                print(
                    "\n"
                    "========== APPLICATION VALIDATION ERROR =========="
                )

                print(
                    "Test email:",
                    self.test_email
                )

                print(
                    "HTTP status:",
                    response.status_code
                )

                print(
                    "Response body:"
                )

                print(
                    response.text[:5000]
                )

                print(
                    "==================================================\n"
                )

                detected_errors = [
                    marker
                    for marker in APPLICATION_ERROR_MARKERS
                    if marker in response_text
                ]

                if detected_errors:

                    response.failure(
                        "Application validation errors: "
                        + ", ".join(detected_errors)
                    )

                else:

                    response.failure(
                        "Application form returned HTTP 200 "
                        "without a confirmed success redirect"
                    )

            # -----------------------------------------------
            # UNEXPECTED HTTP RESPONSE
            # -----------------------------------------------

            else:

                response.failure(
                    f"Application submission HTTP {response.status_code}"
                )

    # ========================================================
    # 6.5 REPEATED CAREER REQUESTS FROM SAME USER
    # ========================================================

    @task(3)
    def repeated_requests(self):

        self.request_page(
            "/jobs/",
            "6.5 Repeated career requests"
        )

    # ========================================================
    # 6.6 MIXED CONCURRENT BROWSING
    # ========================================================

    @task(3)
    def mixed_operations(self):

        page = random.choice(
            MIXED_PAGES
        )

        self.request_page(
            page,
            "6.6 Mixed browsing"
        )


# ============================================================
# 8. CONCURRENCY TEST SHAPE
# ============================================================

class ConcurrencyTestShape(LoadTestShape):

    def __init__(self):

        super().__init__()

        self.start_time = None

    def tick(self):

        if self.start_time is None:

            self.start_time = self.get_run_time()

        elapsed = (
            self.get_run_time()
            - self.start_time
        )

        if elapsed < TEST_DURATION:

            return (
                TOTAL_USERS,
                SPAWN_RATE
            )

        return None
