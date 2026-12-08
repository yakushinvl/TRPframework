from http import HTTPStatus

import pytest
from django.urls import reverse

from students.models import Student


@pytest.mark.django_db
def test_student_registration_creates_user(client):
    """Регистрация создаёт нового студента и перенаправляет на страницу завершения."""
    response = client.post(
        reverse("students:register"),
        data={
            "username": "new_user",
            "name": "новый студент",
            "group": "икбо-03-23",
            "email": "new_user@example.com",
            "password1": "ComplexPass123!",
            "password2": "ComplexPass123!",
        },
    )
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == reverse("students:register_done")
    assert Student.objects.filter(username="new_user").exists()


@pytest.mark.django_db
def test_student_login_and_logout_via_post(client, user):
    """Студент может войти по паролю и выйти через POST-запрос."""
    login_response = client.post(
        reverse("students:login"),
        data={"username": user.username, "password": "test_password123"},
    )
    assert login_response.status_code == HTTPStatus.FOUND
    assert "_auth_user_id" in client.session

    logout_response = client.post(reverse("students:logout"))
    assert logout_response.status_code == HTTPStatus.FOUND
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_profile_requires_login_for_anonymous_user(client):
    """Анонимный пользователь при переходе в профиль перенаправляется на вход."""
    anon_response = client.get(reverse("students:profile"))
    assert anon_response.status_code == HTTPStatus.FOUND
    assert reverse("students:login") in anon_response.url


@pytest.mark.django_db
def test_profile_updates_without_changing_username(authenticated_client, user):
    """При обновлении профиля сохраняется исходный username."""
    original_username = user.username
    update_response = authenticated_client.post(
        reverse("students:profile"),
        data={
            "username": "hacked_username",
            "name": "обновлённое имя",
            "group": "новая-01",
            "email": "updated@example.com",
        },
    )
    assert update_response.status_code == HTTPStatus.FOUND
    user.refresh_from_db()
    assert user.username == original_username
    assert user.name == "обновлённое имя"
    assert user.group == "новая-01"
    assert user.email == "updated@example.com"
