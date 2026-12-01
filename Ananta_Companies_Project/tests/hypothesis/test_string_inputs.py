
import pytest

from hypothesis import given, example, strategies as st
from django.core.files.uploadedfile import SimpleUploadedFile

from Ananta_app.forms import JobApplicationForm


# ============================================================
# COMMON TEST DATA
# ============================================================

def create_application_form(**overrides):
    """
    Creates a JobApplicationForm with valid default data.

    Individual tests can override any field.
    A fresh CV upload is created for every form instance.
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
# HYP-1.1 - EMPTY STRING
# ============================================================

@pytest.mark.parametrize(
    "empty_value",
    ["", " ", "   ", "\t", "\n"],
)
def test_1_1_empty_string(empty_value):

    form = create_application_form(
        name=empty_value
    )

    assert not form.is_valid()

    assert "name" in form.errors


@given(
    st.sampled_from(["", " ", "   ", "\t", "\n"])
)
def test_1_1_optional_fields_accept_empty_string(empty_value):

    form = create_application_form(
        address=empty_value,
        cover_letter=empty_value,
    )

    assert form.is_valid()

    assert form.cleaned_data["address"] == ""
    assert form.cleaned_data["cover_letter"] == ""


# ============================================================
# HYP-1.2 - SINGLE CHARACTER INPUT
# ============================================================

@given(
    st.sampled_from(
        list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
    )
)
def test_1_2_single_character_name_is_rejected(value):

    form = create_application_form(
        name=value
    )

    assert not form.is_valid()

    assert "name" in form.errors


# ============================================================
# HYP-1.3 - VERY LONG TEXT
# ============================================================

@given(
    st.integers(
        min_value=151,
        max_value=5000,
    )
)
def test_1_3_very_long_name_is_rejected(length):

    long_text = "A" * length

    form = create_application_form(
        name=long_text
    )

    assert not form.is_valid()

    assert "name" in form.errors


@given(
    st.integers(
        min_value=1000,
        max_value=10000,
    )
)
def test_1_3_very_long_address_is_accepted(length):

    long_address = "Dhaka " + ("A" * length)

    form = create_application_form(
        address=long_address
    )

    assert form.is_valid()

    assert form.cleaned_data["address"] == long_address


@given(
    st.integers(
        min_value=1000,
        max_value=10000,
    )
)
def test_1_3_very_long_cover_letter_is_accepted(length):

    long_cover_letter = "A" * length

    form = create_application_form(
        cover_letter=long_cover_letter
    )

    assert form.is_valid()

    assert form.cleaned_data["cover_letter"] == long_cover_letter


# ============================================================
# HYP-1.4 - SPECIAL CHARACTERS
# ============================================================

@given(
    st.sampled_from([
        "Dhaka, Bangladesh",
        "House #20, Road-5",
        "Uttara / Sector-13",
        "House (20), Road-5",
        "Owner's Address",
    ])
)
def test_1_4_allowed_special_characters(value):

    form = create_application_form(
        address=value
    )

    assert form.is_valid()

    assert form.cleaned_data["address"] == value


@given(
    st.sampled_from([
        "@#$%^&*",
        "<>{}[]",
        "Name_123",
        "Hello|World",
        "User\\Name",
    ])
)
def test_1_4_unsupported_special_characters(value):

    form = create_application_form(
        name=value
    )

    assert not form.is_valid()

    assert "name" in form.errors


# ============================================================
# HYP-1.5 - UNICODE CHARACTERS
# ============================================================

UNICODE_ALPHABET = (
    "éñøüäö"
    "中文"
    "日本語"
    "Жив"
    "Ελληνικά"
)


@given(
    st.text(
        alphabet=list(UNICODE_ALPHABET),
        min_size=1,
        max_size=100,
    )
)
def test_1_5_unicode_address(value):

    form = create_application_form(
        address=value
    )

    assert form.is_valid()

    assert form.cleaned_data["address"] == value


@given(
    st.text(
        alphabet=list(UNICODE_ALPHABET),
        min_size=1,
        max_size=100,
    )
)
def test_1_5_unicode_cover_letter(value):

    form = create_application_form(
        cover_letter=value
    )

    assert form.is_valid()

    assert form.cleaned_data["cover_letter"] == value


# ============================================================
# HYP-1.6 - BANGLA TEXT
# ============================================================

# Complete Bangla words are used instead of individual
# Unicode characters. This avoids generating standalone
# combining marks without any actual Bangla letters.

BANGLA_WORDS = [
    "বাংলাদেশ",
    "বাংলা",
    "ঢাকা",
    "চট্টগ্রাম",
    "গার্মেন্টস",
    "শিক্ষা",
    "প্রযুক্তি",
    "কর্মসংস্থান",
    "আমি",
    "আগ্রহী",
]

BANGLA_TEXT_STRATEGY = st.lists(
    st.sampled_from(BANGLA_WORDS),
    min_size=1,
    max_size=20,
).map(
    lambda words: " ".join(words)
)


@given(BANGLA_TEXT_STRATEGY)
def test_1_6_bangla_address(value):

    form = create_application_form(
        address=value
    )

    assert form.is_valid()

    assert form.cleaned_data["address"] == value


@given(BANGLA_TEXT_STRATEGY)
def test_1_6_bangla_cover_letter(value):

    form = create_application_form(
        cover_letter=value
    )

    assert form.is_valid()

    assert form.cleaned_data["cover_letter"] == value


# ============================================================
# HYP-1.7 - EMOJI INPUT
# ============================================================

@given(
    st.sampled_from([
        "😀",
        "😂",
        "❤️",
        "🔥",
        "👍",
        "🚀",
        "🎉",
        "😊",
    ])
)
def test_1_7_emoji_in_address_is_rejected(value):

    form = create_application_form(
        address=value
    )

    assert not form.is_valid()

    assert "address" in form.errors


@given(
    st.sampled_from([
        "Hello 😀",
        "Great opportunity 🚀",
        "Thank you ❤️",
        "Excellent work 👍",
    ])
)
def test_1_7_emoji_in_cover_letter_is_rejected(value):

    form = create_application_form(
        cover_letter=value
    )

    assert not form.is_valid()

    assert "cover_letter" in form.errors


# ============================================================
# HYP-1.8 - WHITESPACE ONLY INPUT
# ============================================================

WHITESPACE_STRATEGY = st.text(
    alphabet=[" ", "\t", "\r", "\n"],
    min_size=1,
    max_size=30,
)


@given(WHITESPACE_STRATEGY)
def test_1_8_whitespace_only_name_is_rejected(value):

    form = create_application_form(
        name=value
    )

    assert not form.is_valid()

    assert "name" in form.errors


@given(WHITESPACE_STRATEGY)
def test_1_8_whitespace_only_optional_fields(value):

    form = create_application_form(
        address=value,
        cover_letter=value,
    )

    assert form.is_valid()

    assert form.cleaned_data["address"] == ""
    assert form.cleaned_data["cover_letter"] == ""


# ============================================================
# HYP-1.9 - NEWLINE CHARACTERS
# ============================================================

# Both sides of the newline must contain text.
# This prevents Django's strip() from converting the
# generated value into an empty optional field.

MULTILINE_STRATEGY = st.tuples(
    st.text(
        alphabet=list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        min_size=1,
        max_size=20,
    ),
    st.sampled_from(["\n", "\r", "\r\n"]),
    st.text(
        alphabet=list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        min_size=1,
        max_size=20,
    ),
).map(
    lambda parts: parts[0] + parts[1] + parts[2]
)


@given(MULTILINE_STRATEGY)
def test_1_9_newline_in_address(value):

    form = create_application_form(
        address=value
    )

    assert not form.is_valid()

    assert "address" in form.errors


@given(MULTILINE_STRATEGY)
def test_1_9_newline_in_cover_letter(value):

    form = create_application_form(
        cover_letter=value
    )

    assert not form.is_valid()

    assert "cover_letter" in form.errors


# ============================================================
# HYP-1.10 - HTML-LIKE INPUT
# ============================================================

HTML_STRATEGY = st.sampled_from([
    "<script>alert('xss')</script>",
    "<h1>Hello</h1>",
    "<img src=x>",
    "<iframe>test</iframe>",
    "<b>Bold text</b>",
])


@given(HTML_STRATEGY)
def test_1_10_html_like_address(value):

    form = create_application_form(
        address=value
    )

    assert not form.is_valid()

    assert "address" in form.errors


@given(HTML_STRATEGY)
def test_1_10_html_like_cover_letter(value):

    form = create_application_form(
        cover_letter=value
    )

    assert not form.is_valid()

    assert "cover_letter" in form.errors


# ============================================================
# HYP-1.11 - SQL-LIKE INPUT
# ============================================================

# These examples contain characters permitted by the
# current cover-letter validator.
#
# The test checks that SQL-looking strings are handled
# as ordinary text. It does not execute SQL or prove
# database-level SQL injection protection.

SQL_STRATEGY = st.sampled_from([
    "Robert'); DROP TABLE JobApplication;--",
    "SELECT users FROM accounts",
    "admin' OR '1' OR '1",
    "UPDATE users SET name 'test'",
    "DELETE FROM users WHERE id 1",
])


@given(SQL_STRATEGY)
def test_1_11_sql_like_cover_letter(value):

    form = create_application_form(
        cover_letter=value
    )

    assert form.is_valid()

    assert form.cleaned_data["cover_letter"] == value


# ============================================================
# HYP-1.12 - EXTREMELY UNUSUAL STRINGS
# ============================================================

@given(
    st.text(
        max_size=2048,
    )
)
@example("")
@example("\x00")
@example("\u200b")
@example("বাংলাদেশ 😀 <script>")
@example("SELECT * FROM users;")
@example("A" * 2048)
def test_1_12_unusual_address_strings(value):

    form = create_application_form(
        address=value
    )

    # The form must process unusual strings without
    # raising unexpected exceptions.

    result = form.is_valid()

    assert isinstance(result, bool)

    assert form.errors is not None


@given(
    st.text(
        max_size=2048,
    )
)
@example("")
@example("\x00")
@example("\u200b")
@example("বাংলাদেশ 😀")
@example("<script>alert(1)</script>")
def test_1_12_unusual_cover_letter_strings(value):

    form = create_application_form(
        cover_letter=value
    )

    result = form.is_valid()

    assert isinstance(result, bool)

    assert form.errors is not None
