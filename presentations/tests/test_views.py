from http import HTTPStatus

import pytest
from django.urls import reverse

from events.models import Event
from presentations.models import Presentation


@pytest.mark.django_db
@pytest.mark.parametrize(
    "url_name, kwargs",
    [
        ("presentations:list", {}),
        ("presentations:create", {}),
        ("presentations:detail", {"presentation_id": 1}),
        ("presentations:update", {"presentation_id": 1}),
        ("presentations:cancel", {"presentation_id": 1}),
    ],
)
def test_presentations_require_login_for_anonymous_user(client, url_name, kwargs):
    """Анонимный пользователь перенаправляется на страницу входа."""
    url = reverse(url_name, kwargs=kwargs)
    response = client.get(url)
    assert response.status_code == HTTPStatus.FOUND
    assert reverse("students:login") in response.url


@pytest.mark.django_db
def test_presentation_list_shows_only_owners_active_presentations(
    authenticated_client,
    user,
    another_user,
    event,
    presentation,
    cancelled_presentation,
    completed_presentation,
):
    """В списке отображаются только активные выступления текущего студента."""
    other_event = Event.objects.create(name="чужое мероприятие", max_duration=15)
    foreign_presentation = Presentation.objects.create(
        event=other_event,
        student=another_user,
        title="чужой доклад",
        duration=10,
        score_1=4,
        score_2=4,
    )
    response = authenticated_client.get(reverse("presentations:list"))
    assert response.status_code == HTTPStatus.OK
    items = list(response.context["presentations"])
    assert presentation in items
    assert cancelled_presentation not in items
    assert completed_presentation not in items
    assert foreign_presentation not in items


@pytest.mark.django_db
def test_presentation_create_and_duplicate_active_check(
    authenticated_client, user, event
):
    """Создание выступления привязывает текущего студента и запрещает дубликат на том же мероприятии."""
    response = authenticated_client.post(
        reverse("presentations:create"),
        data={
            "event": event.pk,
            "title": "первый доклад",
            "duration": 10,
            "score_1": 4,
            "score_2": 5,
        },
    )
    assert response.status_code == HTTPStatus.FOUND
    assert Presentation.objects.filter(student=user, event=event).count() == 1

    duplicate_response = authenticated_client.post(
        reverse("presentations:create"),
        data={
            "event": event.pk,
            "title": "второй доклад",
            "duration": 10,
            "score_1": 4,
            "score_2": 4,
        },
    )
    assert duplicate_response.status_code == HTTPStatus.OK
    assert Presentation.objects.filter(student=user, event=event).count() == 1


@pytest.mark.django_db
def test_presentation_update_by_owner(authenticated_client, presentation):
    """Автор может отредактировать своё активное выступление."""
    response = authenticated_client.post(
        reverse("presentations:update", args=[presentation.pk]),
        data={
            "event": presentation.event.pk,
            "title": "обновлённая тема",
            "duration": 12,
            "score_1": 5,
            "score_2": 4,
        },
    )
    assert response.status_code == HTTPStatus.FOUND
    presentation.refresh_from_db()
    assert presentation.title == "обновлённая тема"
    assert presentation.duration == 12


@pytest.mark.django_db
def test_other_user_cannot_access_or_modify_foreign_presentation(
    client, another_user, presentation
):
    """Чужой студент получает 404 при просмотре, редактировании и отмене выступления."""
    client.force_login(another_user)

    assert (
        client.get(reverse("presentations:detail", args=[presentation.pk])).status_code
        == HTTPStatus.NOT_FOUND
    )
    assert (
        client.post(
            reverse("presentations:update", args=[presentation.pk]),
            data={
                "event": presentation.event.pk,
                "title": "попытка подмены",
                "duration": 10,
                "score_1": 5,
                "score_2": 5,
            },
        ).status_code
        == HTTPStatus.NOT_FOUND
    )
    assert (
        client.post(reverse("presentations:cancel", args=[presentation.pk])).status_code
        == HTTPStatus.NOT_FOUND
    )
    presentation.refresh_from_db()
    assert presentation.status == Presentation.Status.ACTIVE


@pytest.mark.django_db
def test_presentation_cancel_requires_post_and_updates_status(
    authenticated_client, presentation
):
    """Отмена выступления запрещена по GET (405) и переводит статус в cancelled по POST."""
    cancel_url = reverse("presentations:cancel", args=[presentation.pk])
    assert authenticated_client.get(cancel_url).status_code == HTTPStatus.METHOD_NOT_ALLOWED

    response = authenticated_client.post(cancel_url)
    assert response.status_code == HTTPStatus.FOUND
    presentation.refresh_from_db()
    assert presentation.status == Presentation.Status.CANCELLED


@pytest.mark.django_db
def test_statistics_page_opens_and_aggregates(client, presentation):
    """Страница статистики открывается и передаёт агрегированные показатели."""
    response = client.get(reverse("presentations:statistics"))
    assert response.status_code == HTTPStatus.OK
    assert response.context["summary"]["total_count"] == 1
    assert response.context["status_counts"]["active"] == 1
