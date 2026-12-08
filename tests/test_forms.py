import io
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tracker.settings")
django.setup()

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from PIL import Image
from events.forms import EventForm
from events.models import Event
from presentations.forms import PresentationFilterForm, PresentationForm
from presentations.models import Presentation
from students.models import Student


def _make_test_image():
    buf = io.BytesIO()
    img = Image.new("RGB", (10, 10), color="red")
    img.save(buf, format="PNG")
    buf.seek(0)
    return SimpleUploadedFile("test.png", buf.read(), content_type="image/png")


def test_filter_form_valid_and_invalid():
    ev = Event.objects.first()
    form_ok = PresentationFilterForm({"event": ev.pk, "sort": "duration"})
    assert form_ok.is_valid()
    assert form_ok.cleaned_data["event"] == ev

    form_bad = PresentationFilterForm({"event": "abc", "status": "wrong", "sort": "hack"})
    assert not form_bad.is_valid()

    client = Client()
    resp = client.get("/presentations/?event=abc&status=wrong")
    assert resp.status_code == 200


def test_presentation_form_validation():
    ev, _ = Event.objects.get_or_create(name="Форма Тест Ивент", defaults={"max_duration": 15})
    st, _ = Student.objects.get_or_create(name="Форма Тест Студент", defaults={"group": "тест-01"})

    Presentation.objects.filter(event=ev, student=st).delete()

    # Некорректное время и балл
    bad_form = PresentationForm({
        "event": ev.pk,
        "student": st.pk,
        "title": "Плохой доклад",
        "duration": 0,
        "score_1": 6.0,
        "score_2": 4.0,
    })
    assert not bad_form.is_valid()
    assert "duration" in bad_form.errors
    assert "score_1" in bad_form.errors

    # Успешное создание через представление
    client = Client()
    resp = client.post("/presentations/create/", {
        "event": ev.pk,
        "student": st.pk,
        "title": "Первый активный доклад",
        "duration": 10,
        "score_1": 4.5,
        "score_2": 4.5,
    })
    assert resp.status_code == 302

    # Попытка создать второй активный доклад для того же студента и мероприятия
    dup_form = PresentationForm({
        "event": ev.pk,
        "student": st.pk,
        "title": "Дублирующий доклад",
        "duration": 8,
        "score_1": 4.0,
        "score_2": 4.0,
    })
    assert not dup_form.is_valid()
    assert dup_form.non_field_errors()


def test_presentation_update_and_cancel():
    ev, _ = Event.objects.get_or_create(name="Тест Редактирования", defaults={"max_duration": 12})
    st, _ = Student.objects.get_or_create(name="Студент Редактирования", defaults={"group": "тест-02"})

    Presentation.objects.filter(event=ev, student=st).delete()

    p = Presentation.objects.create(
        event=ev,
        student=st,
        title="Доклад до правки",
        duration=9,
        score_1=4.0,
        score_2=4.0,
    )

    client = Client()
    # GET edit
    assert client.get(f"/presentations/{p.pk}/edit/").status_code == 200

    # POST edit (не должен конфликтовать сам с собой)
    resp = client.post(f"/presentations/{p.pk}/edit/", {
        "event": ev.pk,
        "student": st.pk,
        "title": "Доклад после правки",
        "duration": 11,
        "score_1": 4.5,
        "score_2": 4.5,
    })
    assert resp.status_code == 302
    p.refresh_from_db()
    assert p.title == "Доклад после правки"

    # GET cancel -> 405 Method Not Allowed
    assert client.get(f"/presentations/{p.pk}/cancel/").status_code == 405

    # POST cancel -> статус CANCELLED
    resp_cancel = client.post(f"/presentations/{p.pk}/cancel/")
    assert resp_cancel.status_code == 302
    p.refresh_from_db()
    assert p.status == Presentation.Status.CANCELLED

    # Отменённый нельзя редактировать -> 404
    assert client.get(f"/presentations/{p.pk}/edit/").status_code == 404

    # После отмены можно снова создать активное выступление на то же мероприятие
    new_form = PresentationForm({
        "event": ev.pk,
        "student": st.pk,
        "title": "Новый после отмены",
        "duration": 10,
        "score_1": 4.0,
        "score_2": 4.0,
    })
    assert new_form.is_valid()


def test_event_form_with_image():
    client = Client()
    assert client.get("/events/create/").status_code == 200

    img_file = _make_test_image()
    form = EventForm(
        data={"name": "Событие с картинкой", "max_duration": 20},
        files={"image": img_file},
    )
    assert form.is_valid()
    ev = form.save()
    assert ev.image
    assert client.get(ev.get_absolute_url()).status_code == 200
    # Удалим тестовый файл изображения, чтобы не засорять media/
    if ev.image and os.path.exists(ev.image.path):
        os.remove(ev.image.path)
    ev.delete()
