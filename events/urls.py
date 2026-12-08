from django.urls import path
from . import views

app_name = "events"

urlpatterns = [
    path("", views.EventListView.as_view(), name="list"),
    path("create/", views.EventCreateView.as_view(), name="create"),
    path("<int:event_id>/", views.EventDetailView.as_view(), name="detail"),
    path("<int:event_id>/edit/", views.EventUpdateView.as_view(), name="update"),
    path("<slug:slug>/", views.EventSlugDetailView.as_view(), name="detail_by_slug"),
]
