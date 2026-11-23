
import pytest

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse


# Clear login rate-limit data before and after each test.
@pytest.fixture(autouse=True)
def clear_login_cache():
    cache.clear()
    yield
    cache.clear()


# TEST 1: Check whether the admin login page opens.
@pytest.mark.django_db
def test_admin_login_page_loads(client):

    response = client.get(reverse("admin_login"))

    assert response.status_code == 200


# TEST 2: Check whether a staff user can log in.
@pytest.mark.django_db
def test_staff_user_can_login(client):

    User = get_user_model()

    User.objects.create_user(
        username="test_staff",
        password="TestPassword@2026",
        is_staff=True,
        is_active=True,
    )

    response = client.post(
        reverse("admin_login"),
        {
            "username": "test_staff",
            "password": "TestPassword@2026",
        },
    )

    assert response.status_code == 302
    assert response.url == reverse("admin_dashboard")
    assert "_auth_user_id" in client.session


# TEST 3: Check whether invalid credentials are rejected.
@pytest.mark.django_db
def test_invalid_login_is_rejected(client):

    response = client.post(
        reverse("admin_login"),
        {
            "username": "wrong_user",
            "password": "WrongPassword@123",
        },
    )

    assert response.status_code == 200
    assert b"Invalid username or password" in response.content


# TEST 4: Check whether an anonymous visitor is blocked
# from accessing the admin dashboard.
@pytest.mark.django_db
def test_anonymous_user_cannot_access_dashboard(client):

    response = client.get(reverse("admin_dashboard"))

    assert response.status_code == 302
    assert reverse("admin_login") in response.url


# TEST 5: Check whether a normal user is blocked
# from accessing the admin jobs page.
@pytest.mark.django_db
def test_normal_user_cannot_access_admin_jobs(client):

    User = get_user_model()

    user = User.objects.create_user(
        username="normal_test_user",
        password="TestPassword@2026",
        is_staff=False,
        is_active=True,
    )

    client.force_login(user)

    response = client.get(reverse("admin_jobs"))

    assert response.status_code == 302
    assert reverse("admin_login") in response.url


# TEST 6: Check whether an authenticated staff user
# can access the admin dashboard.
@pytest.mark.django_db
def test_staff_user_can_access_dashboard(client):

    User = get_user_model()

    staff_user = User.objects.create_user(
        username="dashboard_staff",
        password="TestPassword@2026",
        is_staff=True,
        is_active=True,
    )

    client.force_login(staff_user)

    response = client.get(reverse("admin_dashboard"))

    assert response.status_code == 200


# TEST 7: Check whether three failed login attempts
# temporarily lock further login attempts.
@pytest.mark.django_db
def test_admin_login_rate_limiting(client):

    login_url = reverse("admin_login")

    login_data = {
        "username": "rate_test_user",
        "password": "WrongPassword@123",
    }

    # First failed attempt
    response1 = client.post(login_url, login_data)

    assert response1.status_code == 200

    # Second failed attempt
    response2 = client.post(login_url, login_data)

    assert response2.status_code == 200

    # Third failed attempt should trigger the lock.
    response3 = client.post(login_url, login_data)

    assert response3.status_code == 200
    assert b"Your login has been locked" in response3.content

    # Fourth attempt should be blocked by the lock.
    response4 = client.post(login_url, login_data)

    assert response4.status_code == 200
    assert b"Please wait 10 seconds" in response4.content
