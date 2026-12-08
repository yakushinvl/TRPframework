from django import forms
from events.models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["name", "max_duration", "image"]
        labels = {
            "name": "название мероприятия",
            "max_duration": "лимит выступления (мин)",
            "image": "изображение",
        }
        help_texts = {
            "max_duration": "максимальная длительность одного доклада в минутах",
            "image": "обложка или фото мероприятия (необязательно)",
        }
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "введи название"}
            ),
            "max_duration": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_max_duration(self):
        max_duration = self.cleaned_data["max_duration"]
        if max_duration <= 0:
            raise forms.ValidationError("лимит выступления должен быть больше нуля")
        return max_duration
