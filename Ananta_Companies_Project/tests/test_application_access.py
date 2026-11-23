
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
        username="application_access_staff",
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
# FIXTURE: CREATE AN APPLICATION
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
        name="Private Test Applicant",
        email="private.applicant@example.com",
        phone="01712345678",
        address="Dhaka, Bangladesh",
        cover_letter="This is a private test application.",
        cv=cv_file,
        status="waiting",
    )


# ---------------------------------------------------------
# TEST 1: STAFF CAN VIEW APPLICATION LIST
# ---------------------------------------------------------

@pytest.mark.django_db
def test_staff_can_view_application_list(
    client,
    staff_user,
    application,
):

    client.force_login(staff_user)

    url = reverse("admin_applications")

    response = client.get(url)

    assert response.status_code == 200

    assert application in response.context["applications"]


# ---------------------------------------------------------
# TEST 2: STAFF CAN VIEW APPLICATION DETAILS
# ---------------------------------------------------------

@pytest.mark.django_db
def test_staff_can_view_application_detail(
    client,
    staff_user,
    application,
):

    client.force_login(staff_user)

    url = reverse(
        "admin_application_detail",
        kwargs={"application_id": application.id},
    )

    response = client.get(url)

    assert response.status_code == 200

    assert response.context["application"].id == application.id


# ---------------------------------------------------------
# TEST 3: ANONYMOUS USER CANNOT VIEW APPLICATION LIST
# ---------------------------------------------------------

@pytest.mark.django_db
def test_anonymous_user_cannot_view_application_list(
    client,
    application,
):

    url = reverse("admin_applications")

    response = client.get(url)

    assert response.status_code == 302
    assert reverse("admin_login") in response.url


# ---------------------------------------------------------
# TEST 4: ANONYMOUS USER CANNOT VIEW APPLICATION DETAILS
# ---------------------------------------------------------

@pytest.mark.django_db
def test_anonymous_user_cannot_view_application_detail(
    client,
    application,
):

    url = reverse(
        "admin_application_detail",
        kwargs={"application_id": application.id},
    )

    response = client.get(url)

    assert response.status_code == 302
    assert reverse("admin_login") in response.url


# ---------------------------------------------------------
# TEST 5: NON-STAFF USER CANNOT VIEW APPLICATION LIST
# ---------------------------------------------------------

@pytest.mark.django_db
def test_non_staff_user_cannot_view_application_list(
    client,
    application,
    db,
):

    User = get_user_model()

    normal_user = User.objects.create_user(
        username="normal_list_user",
        password="TestPassword@2026",
        is_staff=False,
        is_active=True,
    )

    client.force_login(normal_user)

    url = reverse("admin_applications")

    response = client.get(url)

    assert response.status_code == 302
    assert reverse("admin_login") in response.url


# ---------------------------------------------------------
# TEST 6: NON-STAFF USER CANNOT VIEW APPLICATION DETAILS
# ---------------------------------------------------------

@pytest.mark.django_db
def test_non_staff_user_cannot_view_application_detail(
    client,
    application,
    db,
):

    User = get_user_model()

    normal_user = User.objects.create_user(
        username="normal_detail_user",
        password="TestPassword@2026",
        is_staff=False,
        is_active=True,
    )

    client.force_login(normal_user)

    url = reverse(
        "admin_application_detail",
        kwargs={"application_id": application.id},
    )

    response = client.get(url)

    assert response.status_code == 302
    assert reverse("admin_login") in response.url


# ---------------------------------------------------------
# TEST 7: NONEXISTENT APPLICATION RETURNS 404
# ---------------------------------------------------------

@pytest.mark.django_db
def test_nonexistent_application_detail_returns_404(
    client,
    staff_user,
):

    client.force_login(staff_user)

    url = reverse(
        "admin_application_detail",
        kwargs={"application_id": 999999},
    )

    response = client.get(url)

    assert response.status_code == 404
