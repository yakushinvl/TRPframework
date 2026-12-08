from django.urls import path
from . import views

app_name = "presentations"

urlpatterns = [
    path("", views.presentation_list, name="list"),
    path("create/", views.presentation_create, name="create"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:presentation_id>/", views.presentation_detail, name="detail"),
    path("<int:presentation_id>/edit/", views.presentation_update, name="update"),
    path("<int:presentation_id>/cancel/", views.presentation_cancel, name="cancel"),
]
