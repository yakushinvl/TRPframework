import pytest

from presentations.models import Presentation


@pytest.mark.django_db
@pytest.mark.parametrize(
    "score_1, score_2, expected_total, expected_result",
    [
        (4.5, 4.5, 9.0, "1 место"),
        (4.0, 4.0, 8.0, "2 место"),
        (3.5, 3.5, 7.0, "3 место"),
        (3.0, 3.0, 6.0, "участник"),
    ],
)
def test_presentation_total_score_and_result(
    user, event, score_1, score_2, expected_total, expected_result
):
    """Свойства total_score и result корректно вычисляют итог выступления."""
    p = Presentation.objects.create(
        event=event,
        student=user,
        title="доклад по баллам",
        duration=10,
        score_1=score_1,
        score_2=score_2,
    )
    assert p.total_score == expected_total
    assert p.result == expected_result


@pytest.mark.django_db
def test_presentation_check_duration_and_cancel(presentation):
    """Методы check_duration, cancel и __str__ работают корректно."""
    assert presentation.check_duration() == "в регламенте"
    presentation.duration = presentation.event.max_duration + 5
    assert presentation.check_duration() == "превышен"

    assert str(presentation) == f"{presentation.student.name} — «{presentation.title}»"

    presentation.cancel()
    presentation.refresh_from_db()
    assert presentation.status == Presentation.Status.CANCELLED
