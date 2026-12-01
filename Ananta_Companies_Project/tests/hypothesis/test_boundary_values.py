
from decimal import Decimal

import pytest
from hypothesis import given, example, strategies as st
from django.core.files.uploadedfile import SimpleUploadedFile

from Ananta_app.forms import JobApplicationForm


# ============================================================
# HELPER
# ============================================================

def create_application_form(**overrides):
    """Create a form with valid default values."""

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
        b"%PDF-1.4\nHypothesis boundary test document",
        content_type="application/pdf",
    )

    return JobApplicationForm(
        data=data,
        files={"cv": cv},
    )


# ============================================================
# D. BOUNDARY VALUE TESTING
# ============================================================

# HYP-4.1: Minimum permitted input length

@given(name=st.text(
    alphabet="abcdefghijklmnopqrstuvwxyz",
    min_size=2,
    max_size=2,
))
def test_4_1_minimum_name_length(name):
    form = create_application_form(name=name)

    assert form.is_valid(), form.errors


@given(phone=st.text(
    alphabet="0123456789",
    min_size=7,
    max_size=7,
))
def test_4_1_minimum_phone_length(phone):
    form = create_application_form(phone=phone)

    assert form.is_valid(), form.errors


def test_4_1_minimum_valid_email_length():
    email = "a@b.co"

    form = create_application_form(email=email)

    assert form.is_valid(), form.errors


# HYP-4.2: One character below minimum

@pytest.mark.parametrize("name", ["A"])
def test_4_2_name_one_character_below_minimum(name):
    form = create_application_form(name=name)

    assert not form.is_valid()
    assert "name" in form.errors


@given(phone=st.text(
    alphabet="0123456789",
    min_size=0,
    max_size=6,
))
@example(phone="123456")
def test_4_2_phone_one_or_more_digits_below_minimum(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-4.3: Maximum permitted input length

def test_4_3_maximum_name_length():
    name = "A" * 150

    assert len(name) == 150

    form = create_application_form(name=name)

    assert form.is_valid(), form.errors


def test_4_3_maximum_email_length():
    # A valid email address with exactly 254 characters.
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


@given(phone=st.text(
    alphabet="0123456789",
    min_size=15,
    max_size=15,
))
@example(phone="123456789012345")
def test_4_3_maximum_phone_length(phone):
    form = create_application_form(phone=phone)

    assert form.is_valid(), form.errors


# HYP-4.4: One character above maximum

def test_4_4_name_one_character_above_maximum():
    name = "A" * 151

    form = create_application_form(name=name)

    assert not form.is_valid()
    assert "name" in form.errors


def test_4_4_email_one_character_above_maximum():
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


@given(phone=st.text(
    alphabet="0123456789",
    min_size=16,
    max_size=30,
))
@example(phone="1234567890123456")
def test_4_4_phone_one_or_more_digits_above_maximum(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-4.5: Zero-value handling

@pytest.mark.parametrize(
    "phone",
    [
        0,
        "0",
        "000000",
    ],
)
def test_4_5_zero_phone_value(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-4.6: Negative numbers

@given(number=st.integers(
    min_value=-10**15,
    max_value=-1,
))
def test_4_6_negative_integer_phone(number):
    form = create_application_form(phone=number)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-4.7: Extremely large integers

@given(number=st.integers(
    min_value=10**16,
    max_value=10**100,
))
def test_4_7_extremely_large_integer_phone(number):
    form = create_application_form(phone=number)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-4.8: Decimal values

@pytest.mark.parametrize(
    "phone",
    [
        Decimal("1234567.0"),
        Decimal("1234567.5"),
        Decimal("0.5"),
        "1234567.89",
    ],
)
def test_4_8_decimal_phone_values(phone):
    form = create_application_form(phone=phone)

    assert not form.is_valid()
    assert "phone" in form.errors


# HYP-4.9: Integer vs. string

def test_4_9_valid_integer_phone_is_converted_to_string():
    # Django CharField converts the integer to a string.
    form = create_application_form(phone=1234567)

    assert form.is_valid(), form.errors
    assert form.cleaned_data["phone"] == "1234567"
    assert isinstance(form.cleaned_data["phone"], str)


def test_4_9_valid_string_phone():
    form = create_application_form(phone="1234567")

    assert form.is_valid(), form.errors
    assert form.cleaned_data["phone"] == "1234567"


@given(number=st.integers(
    min_value=1000000,
    max_value=999999999999999,
))
def test_4_9_integer_and_string_phone_equivalence(number):
    integer_form = create_application_form(phone=number)
    string_form = create_application_form(phone=str(number))

    assert integer_form.is_valid(), integer_form.errors
    assert string_form.is_valid(), string_form.errors

    assert (
        integer_form.cleaned_data["phone"]
        == string_form.cleaned_data["phone"]
    )


# HYP-4.10: None / null values

@pytest.mark.parametrize(
    "field",
    [
        "name",
        "email",
        "phone",
    ],
)
def test_4_10_none_in_required_fields(field):
    form = create_application_form(**{field: None})

    assert not form.is_valid()
    assert field in form.errors


@pytest.mark.parametrize(
    "field",
    [
        "address",
        "cover_letter",
    ],
)
def test_4_10_none_in_optional_fields(field):
    form = create_application_form(**{field: None})

    assert form.is_valid(), form.errors
    assert form.cleaned_data[field] == ""
