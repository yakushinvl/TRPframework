from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView
from students.forms import CustomStudentCreationForm, StudentProfileForm
from tracker.utils import DataMixin

Student = get_user_model()


class RegisterView(DataMixin, CreateView):
    form_class = CustomStudentCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("students:register_done")
    title_page = "регистрация"


class RegisterDoneView(DataMixin, TemplateView):
    template_name = "registration/register_done.html"
    title_page = "регистрация завершена"


class ProfileUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    model = Student
    form_class = StudentProfileForm
    template_name = "registration/profile.html"
    success_url = reverse_lazy("students:profile")
    title_page = "мой профиль"

    def get_object(self, queryset=None):
        return self.request.user
