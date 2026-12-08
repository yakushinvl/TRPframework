from django.urls import path
from . import views

app_name = "presentations"

urlpatterns = [
    path("", views.PresentationListView.as_view(), name="list"),
    path("create/", views.PresentationCreateView.as_view(), name="create"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:presentation_id>/", views.PresentationDetailView.as_view(), name="detail"),
    path("<int:presentation_id>/edit/", views.PresentationUpdateView.as_view(), name="update"),
    path("<int:presentation_id>/cancel/", views.presentation_cancel, name="cancel"),
]
