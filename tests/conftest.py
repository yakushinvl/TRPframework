import pytest
from django.contrib.auth.models import Group, Permission

from events.models import Event
from presentations.models import Presentation
from students.models import Student


@pytest.fixture(autouse=True)
def seed_legacy_db(db):
    """Создаёт базовые записи для совместимости с тестами предыдущих практических работ."""
    u1, created = Student.objects.get_or_create(
        username="user1",
        defaults={
            "email": "user1@example.com",
            "name": "студент первый",
            "group": "тест-01",
        },
    )
    if created:
        u1.set_password("pass1234")
        u1.save()
        group, _ = Group.objects.get_or_create(name="менеджеры выступлений")
        perms = Permission.objects.filter(
            codename__in=["change_presentation", "cancel_presentation"]
        )
        group.permissions.add(*perms)
        u1.groups.add(group)

    u2, created = Student.objects.get_or_create(
        username="user2",
        defaults={
            "email": "user2@example.com",
            "name": "студент второй",
            "group": "тест-02",
        },
    )
    if created:
        u2.set_password("pass1234")
        u2.save()

    ev1, _ = Event.objects.get_or_create(
        name="конференция тест",
        defaults={"max_duration": 15},
    )
    ev2, _ = Event.objects.get_or_create(
        name="семинар тест",
        defaults={"max_duration": 10},
    )
    Presentation.objects.get_or_create(
        event=ev1,
        student=u1,
        title="базовый доклад 1",
        defaults={"duration": 10, "score_1": 4.5, "score_2": 4.5},
    )
    Presentation.objects.get_or_create(
        event=ev2,
        student=u2,
        title="базовый доклад 2",
        defaults={"duration": 8, "score_1": 4.0, "score_2": 4.0},
    )
