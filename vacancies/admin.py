from django.contrib import admin
from .models import Vacancy


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "salary", "city", "source", "is_active", "created_at")
    list_filter = ("source", "is_active", "city")
    search_fields = ("title", "company", "description")
    readonly_fields = ("created_at", "updated_at")
