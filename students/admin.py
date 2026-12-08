from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from presentations.models import Presentation
from students.models import Student


class PresentationInline(admin.TabularInline):
    model = Presentation
    extra = 0
    fields = ("event", "title", "duration", "status")
    autocomplete_fields = ("event",)


@admin.register(Student)
class CustomStudentAdmin(UserAdmin):
    list_display = (
        "id",
        "username",
        "name",
        "group",
        "email",
        "is_staff",
        "is_active",
        "presentations_count",
    )
    list_display_links = ("id", "name", "username")
    search_fields = ("username", "name", "group", "email")
    list_filter = ("group", "is_staff", "is_active")
    ordering = ("name", "username")
    list_per_page = 20
    inlines = (PresentationInline,)

    fieldsets = UserAdmin.fieldsets + (
        ("дополнительная информация", {"fields": ("name", "group")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("дополнительная информация", {"fields": ("name", "group", "email")}),
    )

    @admin.display(description="выступлений")
    def presentations_count(self, obj):
        return obj.presentations.count()
