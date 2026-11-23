
import pytest

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from Ananta_app.models import Job, JobApplication


# Use a temporary media folder for uploaded CV files.
# This prevents test uploads from going into your real media folder.
@pytest.fixture
def media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


# Create a test job in the temporary test database.
@pytest.fixture
def job(db):
    return Job.objects.create(
        title="Python Django Developer",
        department="IT",
        location="Dhaka",
        employment_type="full_time",
        vacancy=2,
        description="Develop and maintain Django applications.",
        requirements="Knowledge of Python and Django.",
    )


# Prepare valid application information.
def valid_application_data():
    return {
        "name": "Mohammad Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Dhaka, Bangladesh",
        "cover_letter": "I am interested in this position.",
        "cv": SimpleUploadedFile(
            "resume.pdf",
            b"%PDF-1.4\nTest PDF content",
            content_type="application/pdf",
        ),
    }


# TEST 1: A visitor can open the job details page.
@pytest.mark.django_db
def test_job_detail_page_loads(client, job):

    url = reverse("job_detail", kwargs={"job_id": job.id})

    response = client.get(url)

    assert response.status_code == 200


# TEST 2: A visitor can open the job application form.
@pytest.mark.django_db
def test_application_form_loads(client, job):

    url = reverse("apply_job", kwargs={"job_id": job.id})

    response = client.get(url)

    assert response.status_code == 200


# TEST 3: A valid application is submitted and saved.
@pytest.mark.django_db
def test_valid_application_is_saved(client, job, media_root):

    url = reverse("apply_job", kwargs={"job_id": job.id})

    response = client.post(
        url,
        valid_application_data(),
    )

    assert response.status_code == 302
    assert response.url == reverse(
        "job_detail",
        kwargs={"job_id": job.id},
    )

    assert JobApplication.objects.count() == 1

    application = JobApplication.objects.get()

    assert application.job == job
    assert application.name == "Mohammad Sami Zaman"
    assert application.email == "sami@example.com"
    assert application.status == "waiting"
    assert application.cv


# TEST 4: The same email cannot apply twice for the same job.
@pytest.mark.django_db
def test_duplicate_application_is_rejected(client, job, media_root):

    url = reverse("apply_job", kwargs={"job_id": job.id})

    # First application.
    response1 = client.post(
        url,
        valid_application_data(),
    )

    assert response1.status_code == 302
    assert JobApplication.objects.count() == 1

    # Second application using the same email.
    second_data = valid_application_data()

    response2 = client.post(
        url,
        second_data,
    )

    assert response2.status_code == 302
    assert response2.url == reverse(
        "job_detail",
        kwargs={"job_id": job.id},
    )

    # The database should still contain only one application.
    assert JobApplication.objects.count() == 1


# TEST 5: The same email can apply for a different job.
@pytest.mark.django_db
def test_same_email_can_apply_for_different_jobs(
    client, job, media_root
):

    another_job = Job.objects.create(
        title="Software Engineer",
        description="Develop software.",
        requirements="Python programming knowledge.",
    )

    first_url = reverse(
        "apply_job",
        kwargs={"job_id": job.id},
    )

    second_url = reverse(
        "apply_job",
        kwargs={"job_id": another_job.id},
    )

    # Apply for the first job.
    response1 = client.post(
        first_url,
        valid_application_data(),
    )

    assert response1.status_code == 302

    # Apply for the second job using the same email.
    response2 = client.post(
        second_url,
        valid_application_data(),
    )

    assert response2.status_code == 302

    assert JobApplication.objects.count() == 2


# TEST 6: Invalid application data must not be saved.
@pytest.mark.django_db
def test_invalid_application_is_not_saved(
    client, job, media_root
):

    url = reverse("apply_job", kwargs={"job_id": job.id})

    data = valid_application_data()
    data["email"] = "invalid-email"

    response = client.post(url, data)

    assert response.status_code == 200
    assert JobApplication.objects.count() == 0


# TEST 7: A nonexistent job ID should return HTTP 404.
@pytest.mark.django_db
def test_nonexistent_job_returns_404(client):

    url = reverse(
        "apply_job",
        kwargs={"job_id": 999999},
    )

    response = client.get(url)

    assert response.status_code == 404
