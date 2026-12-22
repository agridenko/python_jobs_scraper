import logging
from django.core.management.base import BaseCommand
from vacancies.models import Vacancy
from vacancies.scraper.dou import DouScraper

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Парсить вакансії Python з DOU.ua"

    def add_arguments(self, parser):
        parser.add_argument(
            "--pages",
            type=int,
            default=3,
            help="Кількість сторінок для парсингу (за замовчуванням 3)",
        )
        parser.add_argument(
            "--tag",
            type=str,
            default="Python",
            help="Тег для пошуку",
        )

    def handle(self, *args, **options):
        pages = options["pages"]
        tag = options["tag"]

        self.stdout.write(f"🔍 Починаю парсинг DOU: тег='{tag}', сторінок={pages}")

        scraper = DouScraper(search_tag=tag)
        vacancies = scraper.parse_all(max_pages=pages)

        self.stdout.write(f"📦 Знайдено {len(vacancies)} вакансій")

        created, skipped = 0, 0
        for v in vacancies:
            _, is_new = Vacancy.objects.update_or_create(
                link=v.link,
                defaults={
                    "title": v.title,
                    "company": v.company,
                    "salary": v.salary,
                    "city": v.city,
                    "source": v.source,
                    "is_active": True,
                },
            )
            if is_new:
                created += 1
            else:
                skipped += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Готово! Створено: {created}, оновлено: {skipped}"
            )
        )
