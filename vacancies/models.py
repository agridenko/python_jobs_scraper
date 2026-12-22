from django.db import models


class Vacancy(models.Model):

    class Source(models.TextChoices):
        DOU = "DOU", "DOU"
        WORK_UA = "WORK_UA", "Work.ua"
        ROBOTA_UA = "ROBOTA_UA", "Robota.ua"

    title = models.CharField("Назва вакансії", max_length=255)
    company = models.CharField("Компанія", max_length=255)
    salary = models.CharField("Зарплата", max_length=100, blank=True, default="")
    city = models.CharField("Місто", max_length=100, blank=True, default="")
    description = models.TextField("Опис", blank=True, default="")
    link = models.URLField("Посилання", unique=True, db_index=True)
    source = models.CharField(
        "Джерело",
        max_length=20,
        choices=Source.choices,
        default=Source.DOU,
    )
    published_at = models.DateTimeField("Дата публікації", null=True, blank=True)
    is_active = models.BooleanField("Активна", default=True)
    created_at = models.DateTimeField("Створено", auto_now_add=True)
    updated_at = models.DateTimeField("Оновлено", auto_now=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        indexes = [
            models.Index(fields=["source", "is_active"]),
            models.Index(fields=["company"]),
        ]

    def __str__(self):
        return f"{self.title} @ {self.company} ({self.source})"
