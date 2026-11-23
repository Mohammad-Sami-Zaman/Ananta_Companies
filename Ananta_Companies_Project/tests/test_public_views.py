
import pytest
from django.urls import reverse


@pytest.mark.django_db
@pytest.mark.parametrize(
    "url_name",
    [
        "home",
        "about",
        "contact",
        "recognition",
        "clients",
        "jobs",
        "news",
    ],
)
def test_public_pages_load(client, url_name):

    url = reverse(url_name)

    response = client.get(url)

    print(f"\nTesting: {url}")
    print(f"Status code: {response.status_code}")

    assert response.status_code == 200, (
        f"{url} returned {response.status_code}"
    )
