import pytest

from students.forms import CustomStudentCreationForm, StudentProfileForm


@pytest.mark.django_db
def test_custom_student_creation_form_rejects_duplicate_email(user):
    """Форма регистрации отклоняет уже занятый адрес электронной почты."""
    form = CustomStudentCreationForm(
        data={
            "username": "new_student",
            "name": "новый студент",
            "group": "икбо-01-23",
            "email": user.email,
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        }
    )
    assert not form.is_valid()
    assert "email" in form.errors


@pytest.mark.django_db
def test_custom_student_creation_form_rejects_password_matching_username():
    """Форма регистрации не допускает пароль, совпадающий с логином."""
    form = CustomStudentCreationForm(
        data={
            "username": "student123",
            "name": "студент тест",
            "group": "икбо-02-23",
            "email": "student123@example.com",
            "password1": "student123",
            "password2": "student123",
        }
    )
    assert not form.is_valid()
    assert "password2" in form.errors


@pytest.mark.django_db
def test_student_profile_form_excludes_username(user):
    """Форма профиля содержит только допустимые поля и не включает username."""
    form = StudentProfileForm(instance=user)
    assert "username" not in form.fields
    assert set(form.fields.keys()) == {"name", "group", "email"}
