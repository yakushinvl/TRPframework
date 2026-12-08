from django.views.generic import CreateView, DetailView, ListView, UpdateView
from events.forms import EventForm
from events.models import Event
from tracker.utils import DataMixin


class EventListView(DataMixin, ListView):
    model = Event
    template_name = "events/event_list.html"
    context_object_name = "events"
    ordering = ["name"]
    paginate_by = None
    title_page = "мероприятия"


class EventDetailView(DataMixin, DetailView):
    model = Event
    template_name = "events/event_detail.html"
    context_object_name = "event"
    pk_url_kwarg = "event_id"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"мероприятие: {self.object.name}",
        )


class EventSlugDetailView(DataMixin, DetailView):
    model = Event
    template_name = "events/event_detail.html"
    context_object_name = "event"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"мероприятие: {self.object.name}",
        )


class EventCreateView(DataMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = "events/event_form.html"
    title_page = "добавление мероприятия"
    initial = {"max_duration": 10}


class EventUpdateView(DataMixin, UpdateView):
    model = Event
    form_class = EventForm
    template_name = "events/event_form.html"
    context_object_name = "event"
    pk_url_kwarg = "event_id"
    title_page = "редактирование мероприятия"
