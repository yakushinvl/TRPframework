import pytest
from django.urls import reverse

from events.models import Event


@pytest.mark.django_db
def test_event_creation_generates_slug():
    """При создании мероприятия автоматически формируется slug."""
    event = Event.objects.create(name="научная конференция", max_duration=15)
    assert event.slug == "nauchnaia-konferentsiia"
    assert str(event) == "научная конференция (лимит: 15 мин)"
    assert event.get_absolute_url() == reverse(
        "events:detail_by_slug", args=[event.slug]
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "max_duration, expected_is_long",
    [
        (10, False),
        (14, False),
        (15, True),
        (25, True),
    ],
)
def test_event_is_long_generated_field(max_duration, expected_is_long):
    """Вычисляемое поле is_long равно True при max_duration >= 15."""
    event = Event.objects.create(
        name=f"мероприятие {max_duration}",
        max_duration=max_duration,
    )
    event.refresh_from_db()
    assert event.is_long is expected_is_long
