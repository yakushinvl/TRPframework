from http import HTTPStatus

import pytest
from django.urls import reverse

from events.forms import EventForm
from events.models import Event


@pytest.mark.django_db
def test_event_list_and_detail_views(client, event):
    """Список и карточка мероприятия открываются по id и по slug."""
    list_response = client.get(reverse("events:list"))
    assert list_response.status_code == HTTPStatus.OK
    assert event in list_response.context["events"]

    detail_response = client.get(reverse("events:detail", args=[event.pk]))
    assert detail_response.status_code == HTTPStatus.OK
    assert detail_response.context["event"] == event

    slug_response = client.get(reverse("events:detail_by_slug", args=[event.slug]))
    assert slug_response.status_code == HTTPStatus.OK
    assert slug_response.context["event"] == event


@pytest.mark.django_db
def test_event_create_and_update_views(client, event):
    """Создание и редактирование мероприятия сохраняют изменения в базе."""
    create_response = client.post(
        reverse("events:create"),
        data={"name": "новое мероприятие", "max_duration": 20},
    )
    assert create_response.status_code == HTTPStatus.FOUND
    created = Event.objects.get(name="новое мероприятие")
    assert created.max_duration == 20

    update_response = client.post(
        reverse("events:update", args=[event.pk]),
        data={"name": "обновлённое мероприятие", "max_duration": 12},
    )
    assert update_response.status_code == HTTPStatus.FOUND
    event.refresh_from_db()
    assert event.name == "обновлённое мероприятие"
    assert event.max_duration == 12


@pytest.mark.django_db
def test_event_form_rejects_non_positive_duration():
    """Форма мероприятия отклоняет нулевой или отрицательный лимит времени."""
    form = EventForm(data={"name": "семинар", "max_duration": 0})
    assert not form.is_valid()
    assert "max_duration" in form.errors
