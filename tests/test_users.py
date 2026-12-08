import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tracker.settings")
django.setup()

from django.test import Client, RequestFactory
import pytest
from presentations.models import Presentation
from students.context_processors import navigation_context
from students.forms import CustomStudentCreationForm
from students.models import Student

pytestmark = pytest.mark.django_db


def test_registration_validation_and_done_page():
    Student.objects.filter(username="new_reg_user").delete()

    # Проверка: пароль не должен совпадать с логином
    bad_form = CustomStudentCreationForm({
        "username": "samepassuser",
        "name": "Тест",
        "group": "тест-01",
        "email": "same@example.com",
        "password1": "samepassuser",
        "password2": "samepassuser",
    })
    assert not bad_form.is_valid()
    assert "password2" in bad_form.errors

    # Проверка уникальности email
    dup_email_form = CustomStudentCreationForm({
        "username": "unique_login_123",
        "name": "Тест",
        "group": "тест-01",
        "email": "user1@example.com",
        "password1": "StrongPass123",
        "password2": "StrongPass123",
    })
    assert not dup_email_form.is_valid()
    assert "email" in dup_email_form.errors

    # Успешная регистрация и редирект на register-done
    client = Client()
    resp = client.post("/students/register/", {
        "username": "new_reg_user",
        "name": "Новый Студент",
        "group": "тест-05",
        "email": "new_reg_user@example.com",
        "password1": "StrongPass123",
        "password2": "StrongPass123",
    })
    assert resp.status_code == 302
    assert "/students/register-done/" in resp.url
    assert client.get("/students/register-done/").status_code == 200
    assert Student.objects.filter(username="new_reg_user").exists()


def test_login_logout_and_profile():
    u2 = Student.objects.get(username="user2")
    client = Client()

    # Профиль недоступен без авторизации
    resp_anon = client.get("/students/profile/")
    assert resp_anon.status_code == 302
    assert "/students/login/" in resp_anon.url

    # Вход
    resp_login = client.post("/students/login/", {"username": "user2", "password": "pass1234"})
    assert resp_login.status_code == 302

    # Профиль доступен и сохраняет разрешённые поля
    resp_prof = client.get("/students/profile/")
    assert resp_prof.status_code == 200
    assert "user2" in resp_prof.content.decode("utf-8")

    resp_upd = client.post("/students/profile/", {
        "name": "обновлённое имя",
        "group": "тест-99",
        "email": "user2@example.com",
        "username": "hacked_username",  # не должно примениться
    })
    assert resp_upd.status_code == 302
    u2.refresh_from_db()
    assert u2.name == "обновлённое имя"
    assert u2.username == "user2"

    # Вернём исходное имя
    u2.name = "фиии иииоооо"
    u2.group = "тест-02"
    u2.save()

    # Выход через POST
    resp_logout = client.post("/students/logout/")
    assert resp_logout.status_code == 302


def test_access_control_and_ownership():
    u1 = Student.objects.get(username="user1")
    u2 = Student.objects.get(username="user2")
    p_u2 = Presentation.objects.active().filter(student=u2).first()
    assert p_u2 is not None

    # Аноним не имеет доступа к выступлениям, но видит мероприятия и статистику
    anon = Client()
    assert anon.get("/presentations/").status_code == 302
    assert anon.get("/presentations/create/").status_code == 302
    assert anon.get(f"/presentations/{p_u2.pk}/").status_code == 302
    assert anon.get("/events/").status_code == 200
    assert anon.get("/presentations/statistics/").status_code == 200

    # user1 не может открыть, редактировать или отменить выступление user2 (получает 404)
    c1 = Client()
    c1.force_login(u1)
    assert c1.get(f"/presentations/{p_u2.pk}/").status_code == 404
    assert c1.get(f"/presentations/{p_u2.pk}/edit/").status_code == 404
    assert c1.post(f"/presentations/{p_u2.pk}/cancel/").status_code == 404
    p_u2.refresh_from_db()
    assert p_u2.status == Presentation.Status.ACTIVE


def test_groups_permissions_and_navigation_context():
    u1 = Student.objects.get(username="user1")
    u2 = Student.objects.get(username="user2")

    assert u1.has_perm("presentations.change_presentation")
    assert u1.has_perm("presentations.cancel_presentation")
    assert not u2.has_perm("presentations.change_presentation")

    rf = RequestFactory()
    req1 = rf.get("/")
    req1.user = u1
    assert navigation_context(req1)["is_manager"] is True

    req2 = rf.get("/")
    req2.user = u2
    assert navigation_context(req2)["is_manager"] is False
