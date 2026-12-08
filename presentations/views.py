from django.core.paginator import Paginator
from django.db.models import Avg, Count, F, Max, Min, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from events.models import Event
from presentations.forms import PresentationFilterForm, PresentationForm
from presentations.models import Presentation


def presentation_list(request):
    form = PresentationFilterForm(request.GET or None)
    form_valid = form.is_bound and form.is_valid()
    error = "проверь корректность параметров фильтрации" if form.is_bound and not form_valid else None

    qs = Presentation.objects.select_related("event", "student")
    sort = "id"

    if form_valid:
        q = (form.cleaned_data.get("q") or "").strip()
        event = form.cleaned_data.get("event")
        student = form.cleaned_data.get("student")
        status_filter = form.cleaned_data.get("status")
        sort = form.cleaned_data.get("sort") or "id"
        regulation_only = form.cleaned_data.get("regulation")

        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(student__name__icontains=q))
        if event:
            qs = qs.filter(event=event)
        if student:
            qs = qs.filter(student=student)
        if status_filter:
            qs = qs.filter(status=status_filter)
        if regulation_only:
            qs = qs.exclude(duration__gt=F("event__max_duration"))

    sort_fields = {
        "id": "id",
        "title": "title",
        "duration": "duration",
        "-duration": "-duration",
        "student": "student__name",
        "event": "event__name",
    }
    sort_field = sort_fields.get(sort, "id")
    qs = qs.order_by(sort_field, "id")

    paginator = Paginator(qs, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "presentations": page_obj,
        "page_obj": page_obj,
        "form": form,
        "error": error,
    }
    return render(request, "presentations/presentation_list.html", context)


def presentation_detail(request, presentation_id):
    p = get_object_or_404(
        Presentation.objects.select_related("event", "student"),
        pk=presentation_id,
    )
    return render(request, "presentations/presentation_detail.html", {"p": p})


def presentation_create(request):
    if request.method == "POST":
        form = PresentationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("presentations:list")
    else:
        form = PresentationForm(initial={"duration": 10})
    return render(request, "presentations/presentation_form.html", {"form": form})


def presentation_update(request, presentation_id):
    presentation = get_object_or_404(Presentation.objects.active(), pk=presentation_id)
    if request.method == "POST":
        form = PresentationForm(request.POST, instance=presentation)
        if form.is_valid():
            form.save()
            return redirect("presentations:list")
    else:
        form = PresentationForm(instance=presentation)
    return render(
        request,
        "presentations/presentation_form.html",
        {"form": form, "presentation": presentation},
    )


@require_POST
def presentation_cancel(request, presentation_id):
    presentation = get_object_or_404(Presentation.objects.active(), pk=presentation_id)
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
            "events_stats": events_stats,
            "summary": summary,
            "status_counts": status_counts,
            "group_stats": group_stats,
        },
    )
