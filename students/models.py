from django.contrib.auth.models import AbstractUser
from django.db import models


class Student(AbstractUser):
    name = models.CharField(max_length=200, verbose_name="фио студента")
    group = models.CharField(max_length=50, blank=True, default="", verbose_name="группа")

    REQUIRED_FIELDS = ["email", "name"]

    class Meta:
        ordering = ["name"]
        verbose_name = "студент"
        verbose_name_plural = "студенты"

    def __str__(self):
        display_name = self.name or self.username
        if self.group:
            return f"{display_name} ({self.group})"
        return display_name
