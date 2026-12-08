from http import HTTPStatus

import pytest
from django.urls import resolve, reverse

from homepage.views import HomePageView


@pytest.mark.django_db
def test_homepage_url_resolves():
    """Главная страница сопоставляется с HomePageView."""
    match = resolve("/")
    assert match.func.view_class is HomePageView


@pytest.mark.django_db
def test_homepage_opens_for_anonymous_user(client):
    """Главная страница открывается анонимным пользователем."""
    response = client.get(reverse("homepage:index"))
    assert response.status_code == HTTPStatus.OK
    assert "homepage/index.html" in [t.name for t in response.templates]
