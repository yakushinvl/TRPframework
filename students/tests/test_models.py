import pytest

from students.models import Student


@pytest.mark.django_db
def test_student_creation_and_password_hashing():
    """Пароль студента хранится в хешированном виде и проверяется через check_password."""
    student = Student.objects.create_user(
        username="ivanov",
        email="ivanov@example.com",
        password="secret_password_123",
        name="иванов иван",
        group="икбо-01-23",
    )
    assert student.password != "secret_password_123"
    assert student.check_password("secret_password_123")
    assert str(student) == "иванов иван (икбо-01-23)"

    student_no_group = Student.objects.create_user(
        username="petrov",
        email="petrov@example.com",
        password="secret_password_123",
        name="петров пётр",
    )
    assert str(student_no_group) == "петров пётр"
