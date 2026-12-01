
import string
from uuid import uuid4

import pytest

from django.contrib.auth import authenticate, get_user_model
from django.core.cache import cache
from django.urls import reverse

from hypothesis import given, strategies as st


User = get_user_model()


# ============================================================
# HELPERS
# ============================================================

def create_test_user(
    *,
    password="TestPassword@123",
    is_active=True,
    is_staff=False,
    is_superuser=False,
):
    """
    Create a user with a unique username for each test.
    """

    username = f"hypothesis_{uuid4().hex}"

    return User.objects.create_user(
        username=username,
        password=password,
        is_active=is_active,
        is_staff=is_staff,
        is_superuser=is_superuser,
    )


def clear_login_cache():
    """
    Prevent rate-limit state from one test affecting another.
    """

    cache.clear()


# ============================================================
# I. AUTHENTICATION AND AUTHORIZATION LOGIC TESTING
# ============================================================


# ------------------------------------------------------------
# 9.1 Random usernames
# ------------------------------------------------------------

@pytest.mark.django_db
@given(
    username=st.text(
        alphabet=string.ascii_letters + string.digits + "_.-",
        min_size=1,
        max_size=30,
    )
)
def test_9_1_random_unknown_usernames_rejected(username):

    clear_login_cache()

    response = pytest.importorskip("django.test").Client().post(
        reverse("admin_login"),
        {
            "username": username,
            "password": "WrongPassword@123",
        },
    )

    assert response.status_code == 200
    assert response.context["error"] == "Invalid username or password."


# ------------------------------------------------------------
# 9.2 Random password lengths
# ------------------------------------------------------------

@pytest.mark.django_db
@given(
    password=st.text(
        alphabet=string.ascii_letters + string.digits + string.punctuation,
        min_size=1,
        max_size=128,
    )
)
def test_9_2_random_password_lengths_authenticate(password):

    user = create_test_user(
        password=password,
        is_active=True,
        is_staff=True,
    )

    authenticated_user = authenticate(
        username=user.username,
        password=password,
    )

    assert authenticated_user is not None
    assert authenticated_user.pk == user.pk


# ------------------------------------------------------------
# 9.3 Empty password
# ------------------------------------------------------------

@pytest.mark.django_db
def test_9_3_empty_password_rejected():

    user = create_test_user(
        password="CorrectPassword@123",
        is_staff=True,
    )

    authenticated_user = authenticate(
        username=user.username,
        password="",
    )

    assert authenticated_user is None


# ------------------------------------------------------------
# 9.4 Very long password
# ------------------------------------------------------------

@pytest.mark.django_db
def test_9_4_very_long_password_handled():

    password = "A" * 512

    user = create_test_user(
        password=password,
        is_staff=True,
    )

    authenticated_user = authenticate(
        username=user.username,
        password=password,
    )

    assert authenticated_user is not None
    assert authenticated_user.pk == user.pk


# ------------------------------------------------------------
# 9.5 Special characters in password
# ------------------------------------------------------------

@pytest.mark.django_db
@given(
    password=st.text(
        alphabet=string.punctuation,
        min_size=1,
        max_size=40,
    )
)
def test_9_5_special_characters_in_password(password):

    user = create_test_user(
        password=password,
        is_staff=True,
    )

    authenticated_user = authenticate(
        username=user.username,
        password=password,
    )

    assert authenticated_user is not None
    assert authenticated_user.pk == user.pk


# ------------------------------------------------------------
# 9.6 Random user status
# ------------------------------------------------------------

@pytest.mark.django_db
@given(is_active=st.booleans())
def test_9_6_random_active_inactive_user_status(is_active):

    user = create_test_user(
        password="TestPassword@123",
        is_active=is_active,
        is_staff=True,
    )

    authenticated_user = authenticate(
        username=user.username,
        password="TestPassword@123",
    )

    if is_active:
        assert authenticated_user is not None
        assert authenticated_user.pk == user.pk
    else:
        assert authenticated_user is None


# ------------------------------------------------------------
# 9.7 Anonymous user
# ------------------------------------------------------------

@pytest.mark.django_db
def test_9_7_anonymous_user_cannot_access_admin_dashboard():

    clear_login_cache()

    from django.test import Client

    client = Client()

    response = client.get(
        reverse("admin_dashboard")
    )

    assert response.status_code == 302
    assert response.url.startswith(reverse("admin_login"))


# ------------------------------------------------------------
# 9.8 Authenticated staff user
# ------------------------------------------------------------

@pytest.mark.django_db
def test_9_8_authenticated_staff_user_can_access_dashboard():

    from django.test import Client

    user = create_test_user(
        is_active=True,
        is_staff=True,
    )

    client = Client()
    client.force_login(user)

    response = client.get(
        reverse("admin_dashboard")
    )

    assert response.status_code == 200


# ------------------------------------------------------------
# 9.9 Staff vs non-staff
# ------------------------------------------------------------

@pytest.mark.django_db
def test_9_9_staff_vs_non_staff_permissions():

    from django.test import Client

    # Active staff user.
    staff_user = create_test_user(
        is_active=True,
        is_staff=True,
    )

    staff_client = Client()
    staff_client.force_login(staff_user)

    staff_response = staff_client.get(
        reverse("admin_dashboard")
    )

    assert staff_response.status_code == 200

    # Active non-staff user.
    normal_user = create_test_user(
        is_active=True,
        is_staff=False,
    )

    normal_client = Client()
    normal_client.force_login(normal_user)

    normal_response = normal_client.get(
        reverse("admin_dashboard")
    )

    assert normal_response.status_code == 302
    assert normal_response.url.startswith(reverse("admin_login"))


# ------------------------------------------------------------
# 9.10 Superuser vs normal user
# ------------------------------------------------------------

@pytest.mark.django_db
def test_9_10_superuser_vs_normal_user_authorization():

    from django.test import Client

    # Superuser should have administrative access.
    superuser = create_test_user(
        is_active=True,
        is_staff=True,
        is_superuser=True,
    )

    superuser_client = Client()
    superuser_client.force_login(superuser)

    superuser_response = superuser_client.get(
        reverse("admin_dashboard")
    )

    assert superuser_response.status_code == 200

    # Normal user should not have administrative access.
    normal_user = create_test_user(
        is_active=True,
        is_staff=False,
        is_superuser=False,
    )

    normal_client = Client()
    normal_client.force_login(normal_user)

    normal_response = normal_client.get(
        reverse("admin_dashboard")
    )

    assert normal_response.status_code == 302
    assert normal_response.url.startswith(reverse("admin_login"))
