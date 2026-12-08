from django.conf import settings
from django.db import models
from events.models import Event


class PresentationQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=Presentation.Status.ACTIVE)

    def completed(self):
        return self.filter(status=Presentation.Status.COMPLETED)

    def cancelled(self):
        return self.filter(status=Presentation.Status.CANCELLED)


class PresentationManager(models.Manager.from_queryset(PresentationQuerySet)):
    pass


class Presentation(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "активно"
        COMPLETED = "completed", "завершено"
        CANCELLED = "cancelled", "отменено"

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="presentations",
        verbose_name="мероприятие",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="presentations",
        verbose_name="студент",
    )
    title = models.CharField(max_length=250, verbose_name="тема доклада")
    duration = models.PositiveIntegerField(verbose_name="время доклада")
    score_1 = models.FloatField(verbose_name="балл за доклад")
    score_2 = models.FloatField(verbose_name="балл за ответы")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        verbose_name="статус",
    )

    objects = PresentationManager()

    class Meta:
        ordering = ["id"]
        verbose_name = "выступление"
        verbose_name_plural = "выступления"
        permissions = [
            ("cancel_presentation", "может отменять любые выступления"),
        ]

    @property
    def total_score(self):
        return round(self.score_1 + self.score_2, 2)

    @property
    def result(self):
        score = self.total_score
        if score >= 9.0:
            return "1 место"
        elif score >= 8.0:
            return "2 место"
        elif score >= 7.0:
            return "3 место"
        return "участник"

    def check_duration(self):
        if self.duration <= self.event.max_duration:
            return "в регламенте"
        return "превышен"

    def cancel(self):
        self.status = self.Status.CANCELLED
        self.save()

    def __str__(self):
        return f"{self.student.name or self.student.username} — «{self.title}»"
