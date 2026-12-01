
import string

import pytest
from hypothesis import given, example, strategies as st
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client

from Ananta_app.forms import JobApplicationForm
from Ananta_app.models import Job, JobApplication


# ============================================================
# HELPERS
# ============================================================

def create_cv():
    """Return a fresh valid PDF upload for each form submission."""

    return SimpleUploadedFile(
        "test_cv.pdf",
        b"%PDF-1.4\nHypothesis application test document",
        content_type="application/pdf",
    )


def create_application_form(**overrides):
    data = {
        "name": "Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Uttara, Dhaka, Bangladesh",
        "cover_letter": "I am interested in this position.",
    }

    data.update(overrides)

    return JobApplicationForm(
        data=data,
        files={"cv": create_cv()},
    )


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


def application_post_data(**overrides):
    data = {
        "name": "Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Uttara, Dhaka, Bangladesh",
        "cover_letter": "I am interested in this position.",
        "cv": create_cv(),
    }

    data.update(overrides)
    return data


@pytest.fixture
def media_root(settings, tmp_path):
    """Keep uploaded test CV files inside pytest's temporary directory."""
    settings.MEDIA_ROOT = tmp_path


@pytest.fixture
def job(db):
    return create_job()


# ============================================================
# E. JOB APPLICATION FORM TESTING
# ============================================================

# HYP-5.1: Valid applicant name

@given(
    name=st.text(
        alphabet=string.ascii_letters,
        min_size=2,
        max_size=100,
    )
)
@example(name="Sami")
@example(name="Mohammad")
def test_5_1_valid_applicant_name(name):
    form = create_application_form(name=name)

    assert form.is_valid(), form.errors
    assert form.cleaned_data["name"] == name


# HYP-5.2: Empty applicant name

@pytest.mark.parametrize("name", ["", " ", "   "])
def test_5_2_empty_applicant_name(name):
    form = create_application_form(name=name)

    assert not form.is_valid()
    assert "name" in form.errors


# HYP-5.3: Very long applicant name

def test_5_3_name_at_maximum_length():
    name = "A" * 150

    form = create_application_form(name=name)

    assert form.is_valid(), form.errors


def test_5_3_name_above_maximum_length():
    name = "A" * 151

    form = create_application_form(name=name)

    assert not form.is_valid()
    assert "name" in form.errors


# HYP-5.4: Invalid email

@given(
    email=st.sampled_from([
        "invalid-email",
        "missing-domain@",
        "@missing-user.com",
        "two@@example.com",
        "user name@example.com",
    ])
)
def test_5_4_invalid_email(email):
    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


# HYP-5.5: Invalid phone

@given(
    phone=st.sampled_from([
        "123",
        "017-12345678",
        "017 12345678",
        "017ABC45678",
        "+8801712345678",
        "1234567890123456",
    ])
)
def test_5_5_invalid_phone(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-5.6: Missing required fields

@pytest.mark.parametrize(
    "field",
    ["name", "email", "phone", "cv"],
)
def test_5_6_missing_required_field(field):
    data = {
        "name": "Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Dhaka",
        "cover_letter": "I am interested.",
    }

    files = {"cv": create_cv()}

    if field in data:
        data[field] = ""
    else:
        files = {}

    form = JobApplicationForm(data=data, files=files)

    assert not form.is_valid()
    assert field in form.errors


# HYP-5.7: All fields empty

def test_5_7_all_application_fields_empty():
    form = JobApplicationForm(data={}, files={})

    assert not form.is_valid()

    assert "name" in form.errors
    assert "email" in form.errors
    assert "phone" in form.errors
    assert "cv" in form.errors

    # Address and cover letter are optional.
    assert "address" not in form.errors
    assert "cover_letter" not in form.errors


# HYP-5.8: Special characters in applicant details

@pytest.mark.parametrize(
    "field,value",
    [
        ("name", "Sami@Zaman"),
        ("name", "Sami_123"),
        ("name", "Sami😊"),
        ("address", "Dhaka😊"),
        ("cover_letter", "Hello <script>alert(1)</script>"),
    ],
)
def test_5_8_unsupported_special_characters(field, value):
    form = create_application_form(**{field: value})

    assert not form.is_valid()
    assert field in form.errors


@pytest.mark.parametrize(
    "field,value",
    [
        ("name", "Sami Zaman"),
        ("name", "Jean-Pierre"),
        ("name", "O'Connor"),
        ("address", "House #12, Road 5, Dhaka"),
        ("cover_letter", "I have 3 years of experience."),
    ],
)
def test_5_8_permitted_special_characters(field, value):
    form = create_application_form(**{field: value})

    assert form.is_valid(), form.errors


# HYP-5.9: Unicode applicant details

@pytest.mark.parametrize(
    "field,value",
    [
        ("name", "মোহাম্মদ সামি"),
        ("name", "محمد سامي"),
        ("address", "উত্তরা, ঢাকা, বাংলাদেশ"),
        ("cover_letter", "আমি এই পদে আবেদন করতে আগ্রহী।"),
    ],
)
def test_5_9_unicode_applicant_details(field, value):
    form = create_application_form(**{field: value})

    assert form.is_valid(), form.errors


# HYP-5.10: Large text in application fields

@given(
    text=st.text(
        alphabet=string.ascii_letters + " ",
        min_size=1000,
        max_size=5000,
    )
)
def test_5_10_large_address_and_cover_letter(text):
    form = create_application_form(
        address=text,
        cover_letter=text,
    )

    assert form.is_valid(), form.errors
    assert form.cleaned_data["address"] == text.strip()
    assert form.cleaned_data["cover_letter"] == text.strip()


# ============================================================
# E. DUPLICATE APPLICATION TESTING
# ============================================================

# HYP-5.11: Same applicant information, different jobs.
# The view's duplicate rule is per job, not global per email.

@pytest.mark.django_db
def test_5_11_same_email_can_apply_for_different_jobs(
    client,
    media_root,
):
    first_job = create_job(title="Python Developer")
    second_job = create_job(title="Django Developer")

    first_response = client.post(
        f"/jobs/{first_job.pk}/apply/",
        application_post_data(),
    )

    second_response = client.post(
        f"/jobs/{second_job.pk}/apply/",
        application_post_data(),
    )

    assert first_response.status_code == 302
    assert second_response.status_code == 302

    assert JobApplication.objects.filter(
        email="sami@example.com"
    ).count() == 2

    assert JobApplication.objects.filter(
        job=first_job
    ).count() == 1

    assert JobApplication.objects.filter(
        job=second_job
    ).count() == 1


# HYP-5.12: Same email and same job.
# The second application must be blocked.

@pytest.mark.django_db
def test_5_12_same_email_cannot_apply_twice_for_same_job(
    client,
    media_root,
):
    job = create_job()

    first_response = client.post(
        f"/jobs/{job.pk}/apply/",
        application_post_data(),
    )

    assert first_response.status_code == 302
    assert JobApplication.objects.filter(job=job).count() == 1

    second_response = client.post(
        f"/jobs/{job.pk}/apply/",
        application_post_data(),
    )

    assert second_response.status_code == 302

    # The duplicate request must not create another record.
    assert JobApplication.objects.filter(job=job).count() == 1


@pytest.mark.django_db
def test_5_12_duplicate_email_check_is_case_insensitive(
    client,
    media_root,
):
    job = create_job()

    first_response = client.post(
        f"/jobs/{job.pk}/apply/",
        application_post_data(email="sami@example.com"),
    )

    assert first_response.status_code == 302

    second_response = client.post(
        f"/jobs/{job.pk}/apply/",
        application_post_data(email="SAMI@EXAMPLE.COM"),
    )

    assert second_response.status_code == 302
    assert JobApplication.objects.filter(job=job).count() == 1
