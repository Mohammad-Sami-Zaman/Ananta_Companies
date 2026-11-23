
import pytest

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from Ananta_app.models import Job, JobApplication


# ---------------------------------------------------------
# FIXTURE: CREATE A STAFF USER
# ---------------------------------------------------------

@pytest.fixture
def staff_user(db):
    User = get_user_model()

    return User.objects.create_user(
        username="application_staff",
        password="TestPassword@2026",
        is_staff=True,
        is_active=True,
    )


# ---------------------------------------------------------
# FIXTURE: CREATE A JOB
# ---------------------------------------------------------

@pytest.fixture
def job(db):
    return Job.objects.create(
        title="Python Django Developer",
        department="IT",
        location="Dhaka",
        employment_type="full_time",
        vacancy=2,
        description="Develop Django applications.",
        requirements="Python and Django knowledge.",
    )


# ---------------------------------------------------------
# FIXTURE: CREATE A JOB APPLICATION
# ---------------------------------------------------------

@pytest.fixture
def application(job, db, settings, tmp_path):

    settings.MEDIA_ROOT = tmp_path

    cv_file = SimpleUploadedFile(
        "resume.pdf",
        b"%PDF-1.4\nTest PDF content",
        content_type="application/pdf",
    )

    return JobApplication.objects.create(
        job=job,
        name="Test Applicant",
        email="applicant@example.com",
        phone="01712345678",
        address="Dhaka, Bangladesh",
        cover_letter="I am interested in this position.",
        cv=cv_file,
        status="waiting",
    )


# ---------------------------------------------------------
# TEST 1: STAFF CAN UPDATE APPLICATION STATUS
# ---------------------------------------------------------

@pytest.mark.django_db
@pytest.mark.parametrize(
    "new_status",
    [
        "shortlisted",
        "rejected",
        "waiting",
    ],
)
def test_staff_can_update_application_status(
    client,
    staff_user,
    application,
    new_status,
):

    client.force_login(staff_user)

    url = reverse(
        "admin_update_application_status",
        kwargs={"application_id": application.id},
    )

    response = client.post(
        url,
        {"status": new_status},
    )

    application.refresh_from_db()

    assert response.status_code == 302

    assert response.url == reverse(
        "admin_application_detail",
        kwargs={"application_id": application.id},
    )

    assert application.status == new_status


# ---------------------------------------------------------
# TEST 2: INVALID STATUS MUST NOT BE SAVED
# ---------------------------------------------------------

@pytest.mark.django_db
def test_invalid_application_status_is_rejected(
    client,
    staff_user,
    application,
):

    client.force_login(staff_user)

    url = reverse(
        "admin_update_application_status",
        kwargs={"application_id": application.id},
    )

    response = client.post(
        url,
        {"status": "approved"},
    )

    application.refresh_from_db()

    assert response.status_code == 302

    assert application.status == "waiting"


# ---------------------------------------------------------
# TEST 3: GET REQUEST MUST NOT CHANGE APPLICATION STATUS
# ---------------------------------------------------------

@pytest.mark.django_db
def test_get_request_does_not_update_application_status(
    client,
    staff_user,
    application,
):

    client.force_login(staff_user)

    url = reverse(
        "admin_update_application_status",
        kwargs={"application_id": application.id},
    )

    response = client.get(url)

    application.refresh_from_db()

    assert response.status_code == 302

    assert application.status == "waiting"


# ---------------------------------------------------------
# TEST 4: ANONYMOUS USER CANNOT UPDATE APPLICATION STATUS
# ---------------------------------------------------------

@pytest.mark.django_db
def test_anonymous_user_cannot_update_application_status(
    client,
    application,
):

    url = reverse(
        "admin_update_application_status",
        kwargs={"application_id": application.id},
    )

    response = client.post(
        url,
        {"status": "shortlisted"},
    )

    application.refresh_from_db()

    assert response.status_code == 302
    assert reverse("admin_login") in response.url
    assert application.status == "waiting"


# ---------------------------------------------------------
# TEST 5: NON-STAFF USER CANNOT UPDATE APPLICATION STATUS
# ---------------------------------------------------------

@pytest.mark.django_db
def test_non_staff_user_cannot_update_application_status(
    client,
    application,
    db,
):

    User = get_user_model()

    normal_user = User.objects.create_user(
        username="normal_application_user",
        password="TestPassword@2026",
        is_staff=False,
        is_active=True,
    )

    client.force_login(normal_user)

    url = reverse(
        "admin_update_application_status",
        kwargs={"application_id": application.id},
    )

    response = client.post(
        url,
        {"status": "shortlisted"},
    )

    application.refresh_from_db()

    assert response.status_code == 302
    assert reverse("admin_login") in response.url
    assert application.status == "waiting"
