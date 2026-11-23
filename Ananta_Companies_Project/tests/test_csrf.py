
import pytest

from django.test import Client
from django.urls import reverse


@pytest.fixture
def csrf_client():
    return Client(enforce_csrf_checks=True)


@pytest.mark.django_db
def test_admin_login_without_csrf_token_is_rejected(csrf_client):

    # Get the administrator login URL
    url = reverse("admin_login")

    # Submit POST without a CSRF token
    response = csrf_client.post(
        url,
        {
            "username": "invalid_user",
            "password": "invalid_password",
        }
    )

    # Django should reject the request
    assert response.status_code == 403


@pytest.mark.django_db
def test_admin_login_with_invalid_csrf_token_is_rejected(csrf_client):

    url = reverse("admin_login")

    # Submit POST with an invalid CSRF token
    response = csrf_client.post(
        url,
        {
            "username": "invalid_user",
            "password": "invalid_password",
            "csrfmiddlewaretoken": "invalid-token",
        }
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_admin_login_with_valid_csrf_token_is_accepted(csrf_client):

    url = reverse("admin_login")

    # First request: load login page and obtain CSRF cookie
    get_response = csrf_client.get(url)

    assert get_response.status_code == 200
    assert "csrftoken" in csrf_client.cookies

    # Obtain the CSRF token
    csrf_token = csrf_client.cookies["csrftoken"].value

    # Second request: submit POST with valid token
    response = csrf_client.post(
        url,
        {
            "username": "invalid_user",
            "password": "invalid_password",
        },
        HTTP_X_CSRFTOKEN=csrf_token
    )

    # Invalid credentials may be rejected, but CSRF must not reject it
    assert response.status_code != 403
