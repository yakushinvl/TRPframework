import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tracker.settings")
django.setup()

from django.test import Client
import pytest
from events.models import Event
from presentations.models import Presentation
from students.models import Student

pytestmark = pytest.mark.django_db


def test_homepage_template_view():
    client = Client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert "главная – учёт выступлений" in resp.content.decode("utf-8")


def test_presentation_list_view_pagination_and_mixin():
    u1 = Student.objects.get(username="user1")
    client = Client()
    client.force_login(u1)
    resp = client.get("/presentations/")
    assert resp.status_code == 200
    html = resp.content.decode("utf-8")
    assert "список выступлений – учёт выступлений" in html
    assert "page_obj" in resp.context
    assert resp.context["page_obj"].paginator.per_page == 5
    assert "total_presentations" in resp.context


def test_presentation_detail_and_forms_titles():
    u1 = Student.objects.get(username="user1")
    p = Presentation.objects.active().filter(student=u1).first()
    assert p is not None

    client = Client()
    client.force_login(u1)
    resp_detail = client.get(f"/presentations/{p.pk}/")
    assert resp_detail.status_code == 200
    assert f"выступление №{p.pk} – учёт выступлений" in resp_detail.content.decode("utf-8")

    resp_create = client.get("/presentations/create/")
    assert resp_create.status_code == 200
    assert "создание выступления – учёт выступлений" in resp_create.content.decode("utf-8")

    resp_edit = client.get(f"/presentations/{p.pk}/edit/")
    assert resp_edit.status_code == 200
    assert "редактирование выступления – учёт выступлений" in resp_edit.content.decode("utf-8")


def test_event_cbv_views():
    ev = Event.objects.first()
    assert ev is not None

    client = Client()
    resp_list = client.get("/events/")
    assert resp_list.status_code == 200
    assert "мероприятия – учёт выступлений" in resp_list.content.decode("utf-8")

    resp_detail = client.get(ev.get_absolute_url())
    assert resp_detail.status_code == 200
    assert f"мероприятие: {ev.name} – учёт выступлений" in resp_detail.content.decode("utf-8")
