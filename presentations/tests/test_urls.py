from django.urls import resolve, reverse

from presentations.views import (
    PresentationCreateView,
    PresentationDetailView,
    PresentationListView,
    PresentationUpdateView,
    presentation_cancel,
    statistics,
)


def test_presentations_urls_resolve():
    """Маршруты приложения presentations сопоставляются с нужными представлениями."""
    assert resolve(reverse("presentations:list")).func.view_class is PresentationListView
    assert resolve(reverse("presentations:create")).func.view_class is PresentationCreateView
    assert (
        resolve(reverse("presentations:detail", args=[1])).func.view_class
        is PresentationDetailView
    )
    assert (
        resolve(reverse("presentations:update", args=[1])).func.view_class
        is PresentationUpdateView
    )
    assert resolve(reverse("presentations:cancel", args=[1])).func is presentation_cancel
    assert resolve(reverse("presentations:statistics")).func is statistics
