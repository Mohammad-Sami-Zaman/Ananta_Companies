
import pytest

from django.core.files.uploadedfile import SimpleUploadedFile

from hypothesis import given, strategies as st

from Ananta_app.forms import JobApplicationForm


# ============================================================
# HELPERS
# ============================================================

VALID_PDF = b"%PDF-1.4\nTest PDF document content\n%%EOF"


def create_application_form(
    filename="resume.pdf",
    content=VALID_PDF,
    content_type="application/pdf",
    **overrides,
):
    data = {
        "name": "Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Dhaka",
        "cover_letter": "I am interested in this position.",
    }

    data.update(overrides)

    uploaded_file = SimpleUploadedFile(
        filename,
        content,
        content_type=content_type,
    )

    return JobApplicationForm(
        data=data,
        files={"cv": uploaded_file},
    )


# ============================================================
# H. FILE UPLOAD VALIDATION TESTING
# ============================================================


# ------------------------------------------------------------
# 8.1 Valid PDF filename
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "filename",
    [
        "resume.pdf",
        "cv.pdf",
        "applicant_resume.pdf",
        "my-cv-2026.pdf",
    ],
)
def test_8_1_valid_pdf_filename(filename):
    form = create_application_form(filename=filename)

    assert form.is_valid(), form.errors


# ------------------------------------------------------------
# 8.2 Invalid file extension
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "filename",
    [
        "resume.exe",
        "resume.txt",
        "resume.png",
        "resume.html",
        "resume.zip",
    ],
)
def test_8_2_invalid_file_extension_rejected(filename):
    form = create_application_form(filename=filename)

    assert not form.is_valid()
    assert "cv" in form.errors


# ------------------------------------------------------------
# 8.3 Empty filename
# ------------------------------------------------------------

def test_8_3_empty_filename_rejected():
    # Django's SimpleUploadedFile does not permit an empty
    # filename. A whitespace-only filename is accepted by
    # the constructor and can be checked by the form.
    form = create_application_form(filename=" ")

    assert not form.is_valid()
    assert "cv" in form.errors


# ------------------------------------------------------------
# 8.4 Very long filename
# ------------------------------------------------------------

def test_8_4_very_long_filename_rejected():
    filename = ("a" * 120) + ".pdf"

    form = create_application_form(filename=filename)

    assert not form.is_valid()
    assert "cv" in form.errors


# ------------------------------------------------------------
# 8.5 Special characters in filename
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "filename",
    [
        "my-resume.pdf",
        "resume_2026.pdf",
        "resume (final).pdf",
        "resume#1.pdf",
    ],
)
def test_8_5_special_characters_in_filename(filename):
    form = create_application_form(filename=filename)

    assert form.is_valid(), form.errors


# ------------------------------------------------------------
# 8.6 Unicode filename
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "filename",
    [
        "résumé.pdf",
        "আবেদন.pdf",
        "معلومات.pdf",
    ],
)
def test_8_6_unicode_filename(filename):
    form = create_application_form(filename=filename)

    assert form.is_valid(), form.errors


# ------------------------------------------------------------
# 8.7 Random file sizes
# ------------------------------------------------------------

@given(
    extra_size=st.integers(min_value=0, max_value=1000)
)
def test_8_7_random_valid_pdf_sizes(extra_size):
    content = VALID_PDF + (b"A" * extra_size)

    form = create_application_form(content=content)

    assert form.is_valid(), form.errors


def test_8_7_file_above_five_mb_rejected():
    content = VALID_PDF + (
        b"A" * (5 * 1024 * 1024)
    )

    form = create_application_form(content=content)

    assert not form.is_valid()
    assert "cv" in form.errors


# ------------------------------------------------------------
# 8.8 Unexpected MIME types
# ------------------------------------------------------------

def test_8_8_valid_pdf_with_unexpected_mime_type():
    form = create_application_form(
        filename="resume.pdf",
        content=VALID_PDF,
        content_type="application/octet-stream",
    )

    assert form.is_valid(), form.errors


def test_8_8_invalid_content_with_pdf_mime_type_rejected():
    form = create_application_form(
        filename="resume.pdf",
        content=b"This is not a PDF file",
        content_type="application/pdf",
    )

    assert not form.is_valid()
    assert "cv" in form.errors


# ------------------------------------------------------------
# 8.9 Missing file
# ------------------------------------------------------------

def test_8_9_missing_cv_rejected():
    form = JobApplicationForm(
        data={
            "name": "Sami Zaman",
            "email": "sami@example.com",
            "phone": "01712345678",
            "address": "Dhaka",
            "cover_letter": "I am interested.",
        },
        files={},
    )

    assert not form.is_valid()
    assert "cv" in form.errors


# ------------------------------------------------------------
# 8.10 Malformed file content
# ------------------------------------------------------------

@pytest.mark.parametrize(
    "filename,content",
    [
        ("resume.pdf", b""),
        ("resume.pdf", b"NOT A PDF"),
        ("resume.pdf", b"<html>Not a PDF</html>"),
        ("resume.pdf", b"\x00\x01\x02\x03"),
    ],
)
def test_8_10_malformed_file_metadata_rejected(
    filename,
    content,
):
    form = create_application_form(
        filename=filename,
        content=content,
    )

    assert not form.is_valid()
    assert "cv" in form.errors
