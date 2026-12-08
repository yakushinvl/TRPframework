from django.contrib.auth.views import LoginView, LogoutView
from django.urls import resolve, reverse

from students.views import ProfileUpdateView, RegisterDoneView, RegisterView


def test_students_urls_resolve():
    """Маршруты приложения students сопоставляются с нужными представлениями."""
    assert resolve(reverse("students:login")).func.view_class is LoginView
    assert resolve(reverse("students:logout")).func.view_class is LogoutView
    assert resolve(reverse("students:register")).func.view_class is RegisterView
    assert resolve(reverse("students:register_done")).func.view_class is RegisterDoneView
    assert resolve(reverse("students:profile")).func.view_class is ProfileUpdateView
