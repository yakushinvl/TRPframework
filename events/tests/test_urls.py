from django.urls import resolve, reverse

from events.views import (
    EventCreateView,
    EventDetailView,
    EventListView,
    EventSlugDetailView,
    EventUpdateView,
)


def test_events_urls_resolve():
    """Маршруты приложения events сопоставляются с нужными представлениями."""
    assert resolve(reverse("events:list")).func.view_class is EventListView
    assert resolve(reverse("events:create")).func.view_class is EventCreateView
    assert resolve(reverse("events:detail", args=[1])).func.view_class is EventDetailView
    assert resolve(reverse("events:update", args=[1])).func.view_class is EventUpdateView
    assert (
        resolve(reverse("events:detail_by_slug", args=["test-slug"])).func.view_class
        is EventSlugDetailView
    )
