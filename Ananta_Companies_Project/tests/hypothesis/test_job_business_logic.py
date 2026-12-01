
from datetime import date, timedelta

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from hypothesis import given, example, strategies as st

from Ananta_app.forms import JobForm
from Ananta_app.models import Job, JobApplication


# ============================================================
# HELPERS
# ============================================================

def create_job(**overrides):
    data = {
        "title": "Python Developer",
        "department": "IT",
        "location": "Dhaka",
        "employment_type": "full_time",
        "vacancy": 2,
        "salary": "Negotiable",
        "description": "Develop and maintain web applications.",
        "requirements": "Python and Django knowledge.",
    }

    data.update(overrides)

    return Job.objects.create(**data)


def valid_job_form_data(**overrides):
    data = {
        "title": "Python Developer",
        "department": "IT",
        "location": "Dhaka",
        "employment_type": "full_time",
        "vacancy": 2,
        "salary": "Negotiable",
        "description": "Develop and maintain web applications.",
        "requirements": "Python and Django knowledge.",
        "deadline": "",
    }

    data.update(overrides)
    return data


def create_application(job, **overrides):
    data = {
        "name": "Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Dhaka",
        "cover_letter": "I am interested in this position.",
        "cv": SimpleUploadedFile(
            "test_cv.pdf",
            b"%PDF-1.4\nTest CV document",
            content_type="application/pdf",
        ),
        "status": "waiting",
    }

    data.update(overrides)

    return JobApplication.objects.create(
        job=job,
        **data,
    )


# ============================================================
# F. JOB AND BUSINESS LOGIC TESTING
# ============================================================

# HYP-6.1: Job title validation

@given(
    title=st.text(
        alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ ",
        min_size=1,
        max_size=200,
    )
)
def test_6_1_valid_job_title(title):
    form = JobForm(data=valid_job_form_data(title=title))

    assert form.is_valid(), form.errors


def test_6_1_empty_job_title_rejected():
    form = JobForm(data=valid_job_form_data(title=""))

    assert not form.is_valid()
    assert "title" in form.errors


def test_6_1_job_title_above_maximum_length_rejected():
    title = "A" * 201

    form = JobForm(data=valid_job_form_data(title=title))

    assert not form.is_valid()
    assert "title" in form.errors


# HYP-6.2: Job description validation

def test_6_2_empty_job_description_rejected():
    form = JobForm(
        data=valid_job_form_data(description="")
    )

    assert not form.is_valid()
    assert "description" in form.errors


def test_6_2_empty_job_requirements_rejected():
    form = JobForm(
        data=valid_job_form_data(requirements="")
    )

    assert not form.is_valid()
    assert "requirements" in form.errors


@given(
    description=st.text(
        alphabet="abcdefghijklmnopqrstuvwxyz ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789., ",
        min_size=1000,
        max_size=10000,
    )
)
def test_6_2_large_job_description_accepted(description):
    form = JobForm(
        data=valid_job_form_data(description=description)
    )

    # Job.description is a TextField without a configured
    # maximum length in the supplied model.
    assert form.is_valid(), form.errors


# HYP-6.3: Job creation logic

@pytest.mark.django_db
def test_6_3_job_record_created_successfully():
    job = create_job()

    saved_job = Job.objects.get(pk=job.pk)

    assert saved_job.title == "Python Developer"
    assert saved_job.department == "IT"
    assert saved_job.employment_type == "full_time"
    assert saved_job.vacancy == 2


@pytest.mark.django_db
@given(
    vacancy=st.integers(min_value=1, max_value=10000)
)
def test_6_3_job_vacancy_is_saved_correctly(vacancy):
    job = create_job(vacancy=vacancy)

    saved_job = Job.objects.get(pk=job.pk)

    assert saved_job.vacancy == vacancy


# HYP-6.4: JobApplication status validation
# The supplied Job model has no job status field.
# These are application status choices.

@pytest.mark.parametrize(
    "status",
    [
        "waiting",
        "shortlisted",
        "rejected",
    ],
)
@pytest.mark.django_db
def test_6_4_valid_application_status_choices(status):
    job = create_job()

    application = JobApplication(
        job=job,
        name="Sami Zaman",
        email="sami@example.com",
        phone="01712345678",
        cv=SimpleUploadedFile(
            "test_cv.pdf",
            b"%PDF-1.4\nTest CV",
            content_type="application/pdf",
        ),
        status=status,
    )

    application.full_clean()

    assert application.status == status


@pytest.mark.django_db
def test_6_4_invalid_application_status_rejected():
    job = create_job()

    application = JobApplication(
        job=job,
        name="Sami Zaman",
        email="sami@example.com",
        phone="01712345678",
        cv=SimpleUploadedFile(
            "test_cv.pdf",
            b"%PDF-1.4\nTest CV",
            content_type="application/pdf",
        ),
        status="invalid_status",
    )

    with pytest.raises(ValidationError):
        application.full_clean()


# HYP-6.5: Active/inactive jobs
# There is no active/inactive field in the supplied Job model.
# The public jobs view currently returns all jobs.

@pytest.mark.django_db
def test_6_5_public_jobs_view_returns_existing_jobs(client):
    first_job = create_job(title="Python Developer")
    second_job = create_job(title="Django Developer")

    response = client.get("/jobs/")

    assert response.status_code == 200
    assert first_job.title.encode() in response.content
    assert second_job.title.encode() in response.content


# HYP-6.6: Job expiry logic
# The deadline field exists, but the supplied jobs view
# does not filter expired jobs.

@pytest.mark.django_db
def test_6_6_expired_job_currently_remains_in_public_listing(client):
    expired_job = create_job(
        title="Expired Vacancy",
        deadline=date.today() - timedelta(days=1),
    )

    response = client.get("/jobs/")

    assert response.status_code == 200

    # This assertion documents the CURRENT implementation.
    # It is not evidence that expired-job filtering exists.
    assert expired_job.title.encode() in response.content


# HYP-6.7: Job application eligibility
# The supplied apply_job view checks whether the job exists.
# It does not check the deadline.

@pytest.mark.django_db
def test_6_7_existing_job_accepts_application(
    client,
    settings,
    tmp_path,
):
    settings.MEDIA_ROOT = tmp_path

    job = create_job()

    data = {
        "name": "Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Dhaka",
        "cover_letter": "I am interested in this position.",
        "cv": SimpleUploadedFile(
            "test_cv.pdf",
            b"%PDF-1.4\nTest CV",
            content_type="application/pdf",
        ),
    }

    response = client.post(
        f"/jobs/{job.pk}/apply/",
        data,
    )

    assert response.status_code == 302

    assert JobApplication.objects.filter(
        job=job,
        email="sami@example.com",
    ).exists()


# HYP-6.8: Duplicate application logic
# Same email + same job must not create a second record.

@pytest.mark.django_db
def test_6_8_duplicate_application_is_blocked(
    client,
    settings,
    tmp_path,
):
    settings.MEDIA_ROOT = tmp_path

    job = create_job()

    def post_application(email):
        return client.post(
            f"/jobs/{job.pk}/apply/",
            {
                "name": "Sami Zaman",
                "email": email,
                "phone": "01712345678",
                "address": "Dhaka",
                "cover_letter": "I am interested in this position.",
                "cv": SimpleUploadedFile(
                    "test_cv.pdf",
                    b"%PDF-1.4\nTest CV",
                    content_type="application/pdf",
                ),
            },
        )

    first_response = post_application("sami@example.com")
    second_response = post_application("SAMI@EXAMPLE.COM")

    assert first_response.status_code == 302
    assert second_response.status_code == 302

    assert JobApplication.objects.filter(job=job).count() == 1


# HYP-6.9: Record update logic

@pytest.mark.django_db
@given(
    title=st.text(
        alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ ",
        min_size=1,
        max_size=200,
    )
)
def test_6_9_updating_job_preserves_record_identity(title):
    job = create_job()

    original_id = job.pk
    original_created_at = job.created_at

    job.title = title
    job.save()

    updated_job = Job.objects.get(pk=original_id)

    assert updated_job.pk == original_id
    assert updated_job.title == title
    assert updated_job.created_at == original_created_at


# HYP-6.10: Record deletion logic

@pytest.mark.django_db
def test_6_10_deleted_job_is_removed():
    job = create_job()
    job_id = job.pk

    job.delete()

    assert not Job.objects.filter(pk=job_id).exists()


@pytest.mark.django_db
def test_6_10_deleting_job_also_deletes_its_applications():
    job = create_job()

    application = create_application(job)

    application_id = application.pk
    job_id = job.pk

    # JobApplication.job uses on_delete=models.CASCADE.
    job.delete()

    assert not Job.objects.filter(pk=job_id).exists()
    assert not JobApplication.objects.filter(
        pk=application_id
    ).exists()
