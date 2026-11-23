
import pytest

from django.core.files.uploadedfile import SimpleUploadedFile

from Ananta_app.forms import JobApplicationForm


def create_valid_pdf():
    return SimpleUploadedFile(
        "resume.pdf",
        b"%PDF-1.4\nTest PDF content",
        content_type="application/pdf",
    )


def valid_application_data():
    return {
        "name": "Mohammad Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Dhaka, Bangladesh",
        "cover_letter": "I am interested in this position.",
    }


# TEST 1: Valid application data should be accepted.
def test_valid_application_form():

    form = JobApplicationForm(
        data=valid_application_data(),
        files={"cv": create_valid_pdf()},
    )

    assert form.is_valid(), form.errors


# TEST 2: Invalid email should be rejected.
def test_invalid_email_rejected():

    data = valid_application_data()
    data["email"] = "invalid-email"

    form = JobApplicationForm(
        data=data,
        files={"cv": create_valid_pdf()},
    )

    assert not form.is_valid()
    assert "email" in form.errors


# TEST 3: Name containing numbers should be rejected.
def test_invalid_name_rejected():

    data = valid_application_data()
    data["name"] = "Sami123"

    form = JobApplicationForm(
        data=data,
        files={"cv": create_valid_pdf()},
    )

    assert not form.is_valid()
    assert "name" in form.errors


# TEST 4: Phone containing letters should be rejected.
def test_phone_with_letters_rejected():

    data = valid_application_data()
    data["phone"] = "01712ABC678"

    form = JobApplicationForm(
        data=data,
        files={"cv": create_valid_pdf()},
    )

    assert not form.is_valid()
    assert "phone" in form.errors


# TEST 5: Phone shorter than 7 digits should be rejected.
def test_short_phone_rejected():

    data = valid_application_data()
    data["phone"] = "12345"

    form = JobApplicationForm(
        data=data,
        files={"cv": create_valid_pdf()},
    )

    assert not form.is_valid()
    assert "phone" in form.errors


# TEST 6: Missing CV should be rejected.
def test_missing_cv_rejected():

    form = JobApplicationForm(
        data=valid_application_data(),
        files={},
    )

    assert not form.is_valid()
    assert "cv" in form.errors


# TEST 7: Fake PDF content should be rejected.
def test_fake_pdf_rejected():

    fake_pdf = SimpleUploadedFile(
        "fake.pdf",
        b"This is not a real PDF file",
        content_type="application/pdf",
    )

    form = JobApplicationForm(
        data=valid_application_data(),
        files={"cv": fake_pdf},
    )

    assert not form.is_valid()
    assert "cv" in form.errors


# TEST 8: CV larger than 5 MB should be rejected.
def test_oversized_cv_rejected():

    oversized_pdf = SimpleUploadedFile(
        "large.pdf",
        b"%PDF-" + (b"A" * (5 * 1024 * 1024)),
        content_type="application/pdf",
    )

    form = JobApplicationForm(
        data=valid_application_data(),
        files={"cv": oversized_pdf},
    )

    assert not form.is_valid()
    assert "cv" in form.errors
