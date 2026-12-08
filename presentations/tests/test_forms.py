import pytest

from presentations.forms import PresentationFilterForm, PresentationForm


@pytest.mark.django_db
def test_presentation_form_valid_data(event):
    """PresentationForm проходит валидацию при корректных данных."""
    form = PresentationForm(
        data={
            "event": event.pk,
            "title": "архитектура django",
            "duration": 10,
            "score_1": 4.5,
            "score_2": 4.0,
        }
    )
    assert form.is_valid()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "field_name, bad_value",
    [
        ("duration", 0),
        ("score_1", -1),
        ("score_1", 5.5),
        ("score_2", 6),
    ],
)
def test_presentation_form_invalid_fields(event, field_name, bad_value):
    """PresentationForm отклоняет некорректные значения длительности и оценок."""
    data = {
        "event": event.pk,
        "title": "проверка валидации",
        "duration": 10,
        "score_1": 4,
        "score_2": 4,
    }
    data[field_name] = bad_value
    form = PresentationForm(data=data)
    assert not form.is_valid()
    assert field_name in form.errors


@pytest.mark.django_db
def test_presentation_filter_form_valid(event):
    """Форма фильтрации корректно принимает параметры поиска и сортировки."""
    form = PresentationFilterForm(
        data={
            "q": "django",
            "event": event.pk,
            "status": "active",
            "sort": "-duration",
            "regulation": True,
        }
    )
    assert form.is_valid()
