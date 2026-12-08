from django import forms
from events.models import Event
from presentations.models import Presentation
from students.models import Student


class PresentationFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="поиск",
        widget=forms.TextInput(
            attrs={"class": "form-control form-control-sm", "placeholder": "тема или студент"}
        ),
    )
    event = forms.ModelChoiceField(
        queryset=Event.objects.order_by("name"),
        required=False,
        label="мероприятие",
        empty_label="все мероприятия",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    student = forms.ModelChoiceField(
        queryset=Student.objects.order_by("name"),
        required=False,
        label="студент",
        empty_label="все студенты",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    status = forms.ChoiceField(
        required=False,
        label="статус",
        choices=[("", "все статусы"), *Presentation.Status.choices],
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    sort = forms.ChoiceField(
        required=False,
        label="сортировка",
        choices=[
            ("id", "по номеру"),
            ("title", "по названию темы"),
            ("duration", "по времени (возрастание)"),
            ("-duration", "по времени (убывание)"),
            ("student", "по студенту"),
            ("event", "по мероприятию"),
        ],
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    regulation = forms.BooleanField(
        required=False,
        label="только выступления в регламенте",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )


class PresentationForm(forms.ModelForm):
    class Meta:
        model = Presentation
        fields = ["event", "student", "title", "duration", "score_1", "score_2"]
        labels = {
            "event": "мероприятие",
            "student": "студент",
            "title": "тема доклада",
            "duration": "время доклада (мин)",
            "score_1": "балл за доклад",
            "score_2": "балл за ответы",
        }
        help_texts = {
            "event": "выбери мероприятие для выступления",
            "duration": "укажи длительность доклада в минутах",
            "score_1": "оценка от 0 до 5",
            "score_2": "оценка от 0 до 5",
        }
        widgets = {
            "event": forms.Select(attrs={"class": "form-select"}),
            "student": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "введи тему доклада"}
            ),
            "duration": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "score_1": forms.NumberInput(
                attrs={"class": "form-control", "min": 0, "max": 5, "step": "0.1"}
            ),
            "score_2": forms.NumberInput(
                attrs={"class": "form-control", "min": 0, "max": 5, "step": "0.1"}
            ),
        }

    def clean_duration(self):
        duration = self.cleaned_data["duration"]
        if duration <= 0:
            raise forms.ValidationError("время доклада должно быть больше нуля")
        return duration

    def clean_score_1(self):
        score = self.cleaned_data["score_1"]
        if score < 0 or score > 5:
            raise forms.ValidationError("балл за доклад должен быть от 0 до 5")
        return score

    def clean_score_2(self):
        score = self.cleaned_data["score_2"]
        if score < 0 or score > 5:
            raise forms.ValidationError("балл за ответы должен быть от 0 до 5")
        return score

    def clean(self):
        cleaned_data = super().clean()
        event = cleaned_data.get("event")
        student = cleaned_data.get("student")
        if event and student:
            qs = Presentation.objects.active().filter(event=event, student=student)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(
                    "у этого студента уже есть активное выступление на выбранном мероприятии"
                )
        return cleaned_data
