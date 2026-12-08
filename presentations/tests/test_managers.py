import pytest

from presentations.models import Presentation


@pytest.mark.django_db
@pytest.mark.parametrize(
    "manager_method, expected_status",
    [
        ("active", Presentation.Status.ACTIVE),
        ("completed", Presentation.Status.COMPLETED),
        ("cancelled", Presentation.Status.CANCELLED),
    ],
)
def test_presentation_manager_status_filters(
    presentation,
    completed_presentation,
    cancelled_presentation,
    manager_method,
    expected_status,
):
    """Методы менеджера возвращают только выступления с нужным статусом."""
    qs = getattr(Presentation.objects, manager_method)()
    assert qs.count() == 1
    assert qs.first().status == expected_status
