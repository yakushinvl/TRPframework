from django.shortcuts import render
from django.views.generic import TemplateView


class HomePageView(TemplateView):
    template_name = "homepage/index.html"
    extra_context = {"title": "главная"}


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
