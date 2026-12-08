import pytest

from events.models import Event
from presentations.models import Presentation
from students.models import Student


@pytest.fixture
def user(db):
    """Создаёт тестового студента."""
    return Student.objects.create_user(
        username="test_user",
        email="test_user@example.com",
        password="test_password123",
        name="тестовый пользователь",
        group="тест-01",
    )


@pytest.fixture
def another_user(db):
    """Создаёт второго тестового студента для проверки прав доступа."""
    return Student.objects.create_user(
        username="another_user",
        email="another_user@example.com",
        password="test_password123",
        name="другой пользователь",
        group="тест-02",
    )


@pytest.fixture
def event(db):
    """Создаёт тестовое мероприятие."""
    return Event.objects.create(
        name="тестовое мероприятие",
        max_duration=15,
    )


@pytest.fixture
def presentation(db, user, event):
    """Создаёт активное тестовое выступление."""
    return Presentation.objects.create(
        event=event,
        student=user,
        title="тестовый доклад",
        duration=10,
        score_1=4,
        score_2=5,
        status=Presentation.Status.ACTIVE,
    )


@pytest.fixture
def cancelled_presentation(db, user, event):
    """Создаёт отменённое тестовое выступление."""
    return Presentation.objects.create(
        event=event,
        student=user,
        title="отменённый доклад",
        duration=8,
        score_1=5,
        score_2=5,
        status=Presentation.Status.CANCELLED,
    )


@pytest.fixture
def completed_presentation(db, user, event):
    """Создаёт завершённое тестовое выступление."""
    return Presentation.objects.create(
        event=event,
        student=user,
        title="завершённый доклад",
        duration=12,
        score_1=5,
        score_2=5,
        status=Presentation.Status.COMPLETED,
    )


@pytest.fixture
def authenticated_client(client, user):
    """Возвращает тестовый клиент с авторизованным пользователем."""
    client.force_login(user)
    return client
