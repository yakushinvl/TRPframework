from django.shortcuts import get_object_or_404, redirect, render
from events.forms import EventForm
from events.models import Event


def event_list(request):
    events = Event.objects.order_by("name")
    return render(request, "events/event_list.html", {"events": events})


def event_detail(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    return render(request, "events/event_detail.html", {"event": event})


def event_detail_by_slug(request, slug):
    event = get_object_or_404(Event, slug=slug)
    return render(request, "events/event_detail.html", {"event": event})


def event_create(request):
    if request.method == "POST":
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save()
            return redirect(event.get_absolute_url())
    else:
        form = EventForm(initial={"max_duration": 10})
    return render(request, "events/event_form.html", {"form": form})


def event_update(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    if request.method == "POST":
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            event = form.save()
            return redirect(event.get_absolute_url())
    else:
        form = EventForm(instance=event)
    return render(request, "events/event_form.html", {"form": form, "event": event})
