
import string

import pytest
from hypothesis import given, strategies as st

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from Ananta_app.models import Job, JobApplication


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def create_job(**overrides):
    """
    Create a valid Job record using only fields that exist
    in the actual Job model.
    """

    data = {
        "title": "Software Engineer",
        "department": "IT",
        "location": "Dhaka",
        "employment_type": "full_time",
        "vacancy": 2,
        "salary": "Negotiable",
        "description": "Software development and maintenance.",
        "requirements": "Python and Django knowledge.",
    }

    data.update(overrides)

    return Job.objects.create(**data)


def create_application(job, **overrides):
    """
    Create a valid JobApplication record.

    A string file path is sufficient for database model tests.
    These tests do not upload or inspect an actual CV file.
    """

    data = {
        "job": job,
        "name": "Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Dhaka, Bangladesh",
        "cover_letter": "I am interested in this position.",
        "cv": "job_applications/cv/test_cv.pdf",
        "status": "waiting",
    }

    data.update(overrides)

    return JobApplication.objects.create(**data)


# ============================================================
# 7.1 RANDOM VALID JOB TITLES
# ============================================================

@pytest.mark.django_db
@given(
    title=st.text(
        alphabet=string.ascii_letters + " ",
        min_size=1,
        max_size=200,
    ).filter(lambda value: bool(value.strip()))
)
def test_7_1_random_valid_job_titles(title):
    job = create_job(title=title)

    assert job.pk is not None
    assert job.title == title


# ============================================================
# 7.2 RANDOM APPLICANT NAMES
# ============================================================

@pytest.mark.django_db
@given(
    name=st.text(
        alphabet=string.ascii_letters,
        min_size=2,
        max_size=150,
    )
)
def test_7_2_random_applicant_names(name):
    job = create_job()

    application = create_application(
        job,
        name=name,
        email="random_name@example.com",
    )

    application.full_clean()

    assert application.pk is not None
    assert application.name == name


# ============================================================
# 7.3 RANDOM VALID EMAIL ADDRESSES
# ============================================================

@pytest.mark.django_db
@given(email=st.emails())
def test_7_3_random_valid_email_addresses(email):
    job = create_job()

    application = create_application(
        job,
        email=email,
    )

    application.full_clean()

    assert application.pk is not None
    assert application.email == email


# ============================================================
# 7.4 MAXIMUM FIELD LENGTH TESTING
# ============================================================

@pytest.mark.django_db
def test_7_4_maximum_job_title_length():
    job = create_job(
        title="A" * 200,
    )

    job.full_clean()

    assert len(job.title) == 200


@pytest.mark.django_db
def test_7_4_job_title_above_maximum_rejected():
    job = Job(
        title="A" * 201,
        description="Valid description.",
        requirements="Valid requirements.",
    )

    with pytest.raises(ValidationError):
        job.full_clean()


@pytest.mark.django_db
def test_7_4_maximum_applicant_name_length():
    job = create_job()

    application = create_application(
        job,
        name="A" * 150,
    )

    application.full_clean()

    assert len(application.name) == 150


@pytest.mark.django_db
def test_7_4_applicant_name_above_maximum_rejected():
    job = create_job()

    application = create_application(
        job,
        name="A" * 151,
    )

    with pytest.raises(ValidationError):
        application.full_clean()


# ============================================================
# 7.5 OPTIONAL FIELD TESTING
# ============================================================

@pytest.mark.django_db
@pytest.mark.parametrize("value", ["", None])
def test_7_5_optional_job_fields_accept_empty_values(value):
    job = create_job(
        department=value,
        location=value,
        salary=value,
    )

    job.refresh_from_db()

    assert job.department == value
    assert job.location == value
    assert job.salary == value


@pytest.mark.django_db
@pytest.mark.parametrize("value", ["", None])
def test_7_5_optional_application_fields_accept_empty_values(value):
    job = create_job()

    application = create_application(
        job,
        address=value,
        cover_letter=value,
    )

    application.refresh_from_db()

    assert application.address == value
    assert application.cover_letter == value


# ============================================================
# 7.6 DUPLICATE EMAIL TESTING AT DATABASE MODEL LEVEL
# ============================================================

@pytest.mark.django_db
def test_7_6_duplicate_email_for_same_job_rejected():
    """
    The database rejects two applications with the same
    email address for the same job.
    """

    job = create_job()

    create_application(
        job,
        email="duplicate@example.com",
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            create_application(
                job,
                email="duplicate@example.com",
            )

    assert JobApplication.objects.filter(
        job=job,
        email="duplicate@example.com",
    ).count() == 1


@pytest.mark.django_db
def test_7_6_case_insensitive_duplicate_email_rejected():
    """
    The database rejects duplicate email addresses even
    when their capitalization differs.
    """

    job = create_job()

    create_application(
        job,
        email="sami@example.com",
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            create_application(
                job,
                email="SAMI@example.com",
            )

    assert JobApplication.objects.filter(
        job=job,
        email__iexact="sami@example.com",
    ).count() == 1


@pytest.mark.django_db
def test_7_6_same_email_allowed_for_different_jobs():
    """
    The same email address is allowed for different jobs.
    """

    job_one = create_job(title="First Job")
    job_two = create_job(title="Second Job")

    create_application(
        job_one,
        email="same@example.com",
    )

    create_application(
        job_two,
        email="same@example.com",
    )

    assert JobApplication.objects.filter(
        email="same@example.com"
    ).count() == 2


# ============================================================
# 7.7 RANDOM JOB RECORD CREATION
# ============================================================

@pytest.mark.django_db
@given(
    title=st.text(
        alphabet=string.ascii_letters,
        min_size=1,
        max_size=100,
    ),
    vacancy=st.integers(
        min_value=1,
        max_value=1000,
    ),
)
def test_7_7_random_job_record_creation(title, vacancy):
    job = create_job(
        title=title,
        vacancy=vacancy,
    )

    assert job.pk is not None
    assert job.title == title
    assert job.vacancy == vacancy


# ============================================================
# 7.8 RETRIEVED RECORD MATCHES SAVED VALUES
# ============================================================

@pytest.mark.django_db
@given(
    title=st.text(
        alphabet=string.ascii_letters,
        min_size=1,
        max_size=100,
    ),
    vacancy=st.integers(
        min_value=1,
        max_value=500,
    ),
)
def test_7_8_retrieved_record_matches_saved_values(title, vacancy):
    job = create_job(
        title=title,
        vacancy=vacancy,
    )

    retrieved_job = Job.objects.get(pk=job.pk)

    assert retrieved_job.title == title
    assert retrieved_job.vacancy == vacancy
    assert retrieved_job.pk == job.pk


# ============================================================
# 7.9 RECORD UPDATE PRESERVES IDENTITY
# ============================================================

@pytest.mark.django_db
@given(
    new_title=st.text(
        alphabet=string.ascii_letters,
        min_size=1,
        max_size=100,
    ),
    new_vacancy=st.integers(
        min_value=1,
        max_value=500,
    ),
)
def test_7_9_record_update_preserves_identity(
    new_title,
    new_vacancy,
):
    job = create_job()

    original_pk = job.pk
    original_created_at = job.created_at

    job.title = new_title
    job.vacancy = new_vacancy
    job.save()

    updated_job = Job.objects.get(pk=original_pk)

    assert updated_job.pk == original_pk
    assert updated_job.title == new_title
    assert updated_job.vacancy == new_vacancy
    assert updated_job.created_at == original_created_at


# ============================================================
# 7.10 RANDOM JOB DELETION SEQUENCE
# ============================================================

@pytest.mark.django_db
@given(
    delete_count=st.integers(
        min_value=1,
        max_value=10,
    )
)
def test_7_10_random_job_deletion_sequence(delete_count):
    jobs = [
        create_job(title=f"Job {index}")
        for index in range(delete_count)
    ]

    assert Job.objects.count() == delete_count

    for job in jobs:
        job.delete()

    assert Job.objects.count() == 0


# ============================================================
# 7.10 DELETING JOB REMOVES RELATED APPLICATIONS
# ============================================================

@pytest.mark.django_db
def test_7_10_deleting_job_removes_related_applications():
    job = create_job()

    create_application(
        job,
        email="applicant1@example.com",
    )

    create_application(
        job,
        email="applicant2@example.com",
    )

    assert JobApplication.objects.filter(job=job).count() == 2

    job.delete()

    assert not Job.objects.filter(pk=job.pk).exists()

    assert JobApplication.objects.filter(
        job_id=job.pk
    ).count() == 0
