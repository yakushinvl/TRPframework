from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

Student = get_user_model()


class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "неверное имя пользователя или пароль",
        "inactive": "учётная запись отключена",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "имя пользователя"
        self.fields["password"].label = "пароль"


class CustomStudentCreationForm(UserCreationForm):
    username = forms.CharField(label="логин")
    name = forms.CharField(label="имя для отображения")
    group = forms.CharField(label="группа", required=False)
    email = forms.EmailField(required=True, label="электронная почта")

    class Meta(UserCreationForm.Meta):
        model = Student
        fields = ("username", "name", "group", "email")

    field_order = ["username", "name", "group", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        if email and Student.objects.filter(email=email).exists():
            raise forms.ValidationError("этот адрес электронной почты уже используется")
        return email

    def clean_password2(self):
        password2 = self.cleaned_data.get("password2")
        username = self.cleaned_data.get("username")
        if username and password2 and username.lower() == password2.lower():
            raise forms.ValidationError("пароль не должен совпадать с именем пользователя")
        return password2


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ("name", "group", "email")
        labels = {
            "name": "имя для отображения",
            "group": "группа",
            "email": "электронная почта",
        }
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "group": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }
