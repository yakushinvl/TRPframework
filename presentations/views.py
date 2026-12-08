from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, Count, F, Max, Min
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from events.models import Event
from presentations.forms import PresentationFilterForm, PresentationForm
from presentations.models import Presentation
from tracker.utils import DataMixin


class PresentationListView(LoginRequiredMixin, DataMixin, ListView):
    model = Presentation
    template_name = "presentations/presentation_list.html"
    context_object_name = "presentations"
    allow_empty = True
    title_page = "список выступлений"
    extra_context = {
        "page_description": "твои активные выступления, фильтрация и сортировка",
    }

    def get_queryset(self):
        self.filter_form = PresentationFilterForm(self.request.GET or None)
        self.filter_valid = self.filter_form.is_bound and self.filter_form.is_valid()

        qs = (
            Presentation.objects.active()
            .filter(student=self.request.user)
            .select_related("event", "student")
        )
        sort = "id"

        if self.filter_valid:
            q = (self.filter_form.cleaned_data.get("q") or "").strip()
            event = self.filter_form.cleaned_data.get("event")
            status_filter = self.filter_form.cleaned_data.get("status")
            sort = self.filter_form.cleaned_data.get("sort") or "id"
            regulation_only = self.filter_form.cleaned_data.get("regulation")

            if q:
                qs = qs.filter(title__icontains=q)
            if event:
                qs = qs.filter(event=event)
            if status_filter:
                qs = qs.filter(status=status_filter)
            if regulation_only:
                qs = qs.exclude(duration__gt=F("event__max_duration"))

        sort_fields = {
            "id": "id",
            "title": "title",
            "duration": "duration",
            "-duration": "-duration",
            "event": "event__name",
        }
        sort_field = sort_fields.get(sort, "id")
        return qs.order_by(sort_field, "id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        error = (
            "проверь корректность параметров фильтрации"
            if self.filter_form.is_bound and not self.filter_valid
            else None
        )
        return self.get_mixin_context(
            context,
            form=self.filter_form,
            error=error,
            total_presentations=context["paginator"].count,
        )


class PresentationDetailView(LoginRequiredMixin, DataMixin, DetailView):
    model = Presentation
    template_name = "presentations/presentation_detail.html"
    context_object_name = "p"
    pk_url_kwarg = "presentation_id"

    def get_queryset(self):
        return Presentation.objects.filter(student=self.request.user).select_related(
            "event", "student"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"выступление №{self.object.pk}",
        )


class PresentationCreateView(LoginRequiredMixin, DataMixin, CreateView):
    model = Presentation
    form_class = PresentationForm
    template_name = "presentations/presentation_form.html"
    context_object_name = "presentation"
    success_url = reverse_lazy("presentations:list")
    title_page = "создание выступления"
    initial = {"duration": 10}

    def form_valid(self, form):
        event = form.cleaned_data["event"]
        if Presentation.objects.active().filter(event=event, student=self.request.user).exists():
            form.add_error(
                None,
                "у тебя уже есть активное выступление на выбранном мероприятии",
            )
            return self.form_invalid(form)
        form.instance.student = self.request.user
        return super().form_valid(form)


class PresentationUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    model = Presentation
    form_class = PresentationForm
    template_name = "presentations/presentation_form.html"
    context_object_name = "presentation"
    pk_url_kwarg = "presentation_id"
    success_url = reverse_lazy("presentations:list")
    title_page = "редактирование выступления"

    def get_queryset(self):
        return Presentation.objects.active().filter(student=self.request.user)

    def form_valid(self, form):
        event = form.cleaned_data["event"]
        if (
            Presentation.objects.active()
            .filter(event=event, student=self.request.user)
            .exclude(pk=self.object.pk)
            .exists()
        ):
            form.add_error(
                None,
                "у тебя уже есть активное выступление на выбранном мероприятии",
            )
            return self.form_invalid(form)
        return super().form_valid(form)


@login_required
@require_POST
def presentation_cancel(request, presentation_id):
    presentation = get_object_or_404(
        Presentation.objects.active(),
        pk=presentation_id,
        student=request.user,
    )
    presentation.cancel()
    return redirect("presentations:list")


def statistics(request):
    events_stats = Event.objects.annotate(
        count=Count("presentations"),
        avg_duration=Avg("presentations__duration"),
        avg_score=Avg(F("presentations__score_1") + F("presentations__score_2")),
    ).order_by("-count", "name")

    summary = Presentation.objects.aggregate(
        total_count=Count("id"),
        avg_duration=Avg("duration"),
        min_duration=Min("duration"),
        max_duration=Max("duration"),
        avg_score=Avg(F("score_1") + F("score_2")),
    )

    status_counts = {
        "active": Presentation.objects.active().count(),
        "completed": Presentation.objects.completed().count(),
        "cancelled": Presentation.objects.cancelled().count(),
    }

    group_stats = (
        Presentation.objects
        .values("event__name")
        .annotate(total=Count("id"), avg_score=Avg(F("score_1") + F("score_2")))
        .order_by("event__name")
    )

    return render(
        request,
        "presentations/statistics.html",
        {
            "title": "статистика",
            "events_stats": events_stats,
            "summary": summary,
            "status_counts": status_counts,
            "group_stats": group_stats,
        },
    )
