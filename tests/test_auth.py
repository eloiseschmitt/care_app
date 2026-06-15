import pytest
from django.contrib.auth.models import User

from apps.workers.models import Worker


def signup_payload(email="worker@example.com"):
    return {
        "first_name": "Alice",
        "last_name": "Martin",
        "email": email,
        "phone_number": "0601020304",
        "password1": "StrongPass123!",
        "password2": "StrongPass123!",
    }


@pytest.mark.django_db
def test_app_redirects_anonymous_user_to_login(client):
    response = client.get("/app/")

    assert response.status_code == 302
    assert response["Location"].startswith("/accounts/login/")


@pytest.mark.django_db
def test_login_page_links_to_worker_signup(client):
    response = client.get("/accounts/login/")

    assert response.status_code == 200
    assert b"Cr\xc3\xa9er un compte intervenant" in response.content
    assert b"/accounts/signup/" in response.content


@pytest.mark.django_db
def test_worker_signup_creates_user_and_worker(client):
    response = client.post("/accounts/signup/", signup_payload())

    assert response.status_code == 302
    assert response["Location"] == "/app/"

    user = User.objects.get(email="worker@example.com")
    worker = Worker.objects.get(user=user)
    assert user.username == "worker@example.com"
    assert user.first_name == "Alice"
    assert user.last_name == "Martin"
    assert user.is_staff is False
    assert user.is_superuser is False
    assert worker.phone_number == "0601020304"
    assert worker.is_active is True


@pytest.mark.django_db
def test_worker_signup_logs_user_in(client):
    client.post("/accounts/signup/", signup_payload())

    response = client.get("/app/")

    assert response.status_code == 200


@pytest.mark.django_db
def test_worker_signup_rejects_duplicate_email(client):
    User.objects.create_user(
        username="existing",
        email="worker@example.com",
        password="password",
    )

    response = client.post("/accounts/signup/", signup_payload())

    assert response.status_code == 200
    assert b"Un compte existe d\xc3\xa9j\xc3\xa0 avec cet email." in response.content
    assert User.objects.filter(email="worker@example.com").count() == 1
    assert Worker.objects.count() == 0


@pytest.mark.django_db
def test_worker_signup_never_creates_staff_or_superuser(client):
    client.post("/accounts/signup/", signup_payload())

    user = User.objects.get(email="worker@example.com")
    assert user.is_staff is False
    assert user.is_superuser is False


@pytest.mark.django_db
def test_worker_signup_account_cannot_access_admin(client):
    client.post("/accounts/signup/", signup_payload())

    response = client.get("/admin/")

    assert response.status_code == 302
    assert "/admin/login/" in response["Location"]


@pytest.mark.django_db
def test_worker_can_login_with_email(client):
    user = User.objects.create_user(
        username="worker",
        email="worker@example.com",
        password="StrongPass123!",
    )
    Worker.objects.create(user=user)

    response = client.post(
        "/accounts/login/",
        {"username": "worker@example.com", "password": "StrongPass123!"},
    )

    assert response.status_code == 302
    assert response["Location"] == "/app/"
