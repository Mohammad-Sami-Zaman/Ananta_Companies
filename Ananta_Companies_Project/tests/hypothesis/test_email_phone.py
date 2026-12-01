
import string

import pytest
from hypothesis import given, example, strategies as st
from django.core.files.uploadedfile import SimpleUploadedFile

from Ananta_app.forms import JobApplicationForm


# ============================================================
# HELPER
# ============================================================

def create_application_form(**overrides):
    """
    Creates a JobApplicationForm with valid default values.
    Individual tests can override email or phone.
    """

    data = {
        "name": "Sami Zaman",
        "email": "sami@example.com",
        "phone": "01712345678",
        "address": "Uttara, Dhaka, Bangladesh",
        "cover_letter": "I am interested in this position.",
    }

    data.update(overrides)

    cv = SimpleUploadedFile(
        "test_cv.pdf",
        b"%PDF-1.4\nHypothesis test document",
        content_type="application/pdf",
    )

    return JobApplicationForm(
        data=data,
        files={"cv": cv},
    )


# ============================================================
# B. EMAIL VALIDATION TESTING
# ============================================================

# HYP-2.1: Valid email addresses
VALID_EMAIL_STRATEGY = (
    st.text(
        alphabet=string.ascii_letters + string.digits,
        min_size=1,
        max_size=40,
    ).map(lambda username: username + "@example.com")
)


@given(email=VALID_EMAIL_STRATEGY)
@example(email="sami@example.com")
@example(email="john.doe@example.com")
@example(email="john+career@example.com")
@example(email="user123@gmail.com")
def test_2_1_valid_email_addresses(email):
    form = create_application_form(email=email)

    assert form.is_valid(), form.errors


# HYP-2.2: Missing @ symbol
@given(
    username=st.text(
        alphabet=string.ascii_letters + string.digits,
        min_size=1,
        max_size=30,
    ),
    domain=st.sampled_from(["example.com", "gmail.com", "company.org"]),
)
def test_2_2_email_missing_at_symbol(username, domain):
    email = username + domain

    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


# HYP-2.3: Missing domain
@given(
    username=st.text(
        alphabet=string.ascii_letters + string.digits,
        min_size=1,
        max_size=30,
    )
)
@example(username="sami")
def test_2_3_email_missing_domain(username):
    email = username + "@"

    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


# HYP-2.4: Missing username
@given(
    domain=st.sampled_from([
        "example.com",
        "gmail.com",
        "company.org",
    ])
)
def test_2_4_email_missing_username(domain):
    email = "@" + domain

    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


# HYP-2.5: Multiple @ symbols
@given(
    username=st.text(
        alphabet=string.ascii_letters + string.digits,
        min_size=1,
        max_size=20,
    )
)
def test_2_5_email_multiple_at_symbols(username):
    email = username + "@example@gmail.com"

    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


# HYP-2.6: Uppercase email
@given(
    username=st.text(
        alphabet=string.ascii_letters + string.digits,
        min_size=1,
        max_size=30,
    )
)
def test_2_6_uppercase_email(username):
    email = username.upper() + "@EXAMPLE.COM"

    form = create_application_form(email=email)

    assert form.is_valid(), form.errors

    # Your clean_email() method converts email to lowercase.
    assert form.cleaned_data["email"] == email.lower()


# HYP-2.7: Long email addresses
def test_2_7_long_email_within_field_limit():
    # Total length: 254 characters.
    email = (
        ("a" * 64)
        + "@"
        + ("b" * 63)
        + "."
        + ("c" * 63)
        + "."
        + ("d" * 61)
    )

    assert len(email) == 254

    form = create_application_form(email=email)

    assert form.is_valid(), form.errors


def test_2_7_email_exceeding_field_limit():
    # Total length: 255 characters.
    email = (
        ("a" * 64)
        + "@"
        + ("b" * 63)
        + "."
        + ("c" * 63)
        + "."
        + ("d" * 62)
    )

    assert len(email) == 255

    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


# HYP-2.8: Special characters in email
@pytest.mark.parametrize(
    "email",
    [
        "john.doe@example.com",
        "john+career@example.com",
        "john_doe@example.com",
        "john-doe@example.com",
        "user123@example.com",
    ],
)
def test_2_8_valid_special_characters_in_email(email):
    form = create_application_form(email=email)

    assert form.is_valid(), form.errors


@pytest.mark.parametrize(
    "email",
    [
        "john doe@example.com",
        "john()@example.com",
        "john..doe@example.com",
        "john@example..com",
    ],
)
def test_2_8_invalid_special_characters_in_email(email):
    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


# HYP-2.9: Unicode email input
@pytest.mark.parametrize(
    "email",
    [
        "সামি@example.com",
        "用户@example.com",
        "user😊@example.com",
        "user＠example.com",
    ],
)
def test_2_9_unicode_email_input(email):
    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


@given(email=st.text(max_size=100))
@example(email="সামি@example.com")
@example(email="user😊@example.com")
@example(email="user＠example.com")
def test_2_9_arbitrary_unicode_email_does_not_crash(email):
    form = create_application_form(email=email)

    result = form.is_valid()

    assert isinstance(result, bool)
    assert form.errors is not None


# HYP-2.10: Empty email
@pytest.mark.parametrize(
    "email",
    [
        "",
        " ",
        "   ",
    ],
)
def test_2_10_empty_email(email):
    form = create_application_form(email=email)

    assert not form.is_valid()
    assert "email" in form.errors


# ============================================================
# C. PHONE NUMBER VALIDATION TESTING
# ============================================================

# Your phone validator accepts ASCII digits only,
# with a length between 7 and 15 digits.

VALID_PHONE_STRATEGY = st.text(
    alphabet="0123456789",
    min_size=7,
    max_size=15,
)


# HYP-3.1: Valid Bangladeshi phone number
@given(phone=VALID_PHONE_STRATEGY)
@example(phone="01712345678")
@example(phone="01812345678")
@example(phone="01912345678")
def test_3_1_valid_bangladeshi_phone_number(phone):
    form = create_application_form(phone=phone)

    assert form.is_valid(), form.errors


# HYP-3.2: Short phone number
@given(
    phone=st.text(
        alphabet="0123456789",
        min_size=0,
        max_size=6,
    )
)
@example(phone="123456")
@example(phone="12345")
def test_3_2_short_phone_number(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-3.3: Long phone number
@given(
    phone=st.text(
        alphabet="0123456789",
        min_size=16,
        max_size=40,
    )
)
@example(phone="0171234567890123")
def test_3_3_long_phone_number(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-3.4: Alphabetic characters
@given(
    letters=st.text(
        alphabet=string.ascii_letters,
        min_size=1,
        max_size=10,
    )
)
def test_3_4_alphabetic_characters_in_phone(letters):
    phone = "017" + letters + "45678"

    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-3.5: Special characters
@pytest.mark.parametrize(
    "phone",
    [
        "017-1234-5678",
        "017 1234 5678",
        "017.1234.5678",
        "(017)12345678",
        "017+12345678",
    ],
)
def test_3_5_special_characters_in_phone(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-3.6: Country code
def test_3_6_country_code_with_plus_prefix_is_rejected():
    phone = "+8801712345678"

    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


def test_3_6_country_code_without_plus_is_accepted():
    # 880 + local number = 13 digits.
    # The current validator accepts digits only.
    phone = "8801712345678"

    form = create_application_form(phone=phone)

    assert form.is_valid(), form.errors


# HYP-3.7: Empty phone number
@pytest.mark.parametrize(
    "phone",
    [
        "",
        " ",
        "   ",
    ],
)
def test_3_7_empty_phone_number(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-3.8: Leading zero
@given(
    remaining_digits=st.text(
        alphabet="0123456789",
        min_size=6,
        max_size=10,
    )
)
def test_3_8_leading_zero_is_preserved(remaining_digits):
    phone = "0" + remaining_digits

    form = create_application_form(phone=phone)

    assert form.is_valid(), form.errors

    # Phone numbers are strings, not integers.
    # Therefore, the leading zero must remain.
    assert form.cleaned_data["phone"] == phone
    assert form.cleaned_data["phone"].startswith("0")
