import logging
from typing import List

from .base import BaseScraper, VacancyDTO

logger = logging.getLogger(__name__)


class DouScraper(BaseScraper):
    """Парсер вакансій з jobs.dou.ua за тегом Python."""

    BASE_URL = "https://jobs.dou.ua/vacancies/"
    SOURCE = "DOU"
    REQUEST_DELAY = 3  # DOU просить бути ввічливими

    def __init__(self, search_tag: str = "Python"):
        super().__init__()
        self.search_tag = search_tag

    def _build_url(self, page: int) -> str:
        params = {
            "category": "Python",
            "page": page,
        }
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{self.BASE_URL}?{query}"

    def parse_page(self, page: int) -> List[VacancyDTO]:
        soup = self.fetch(self._build_url(page))
        if not soup:
            return []

        vacancies = []
        # DOU використовує клас .l-vacancy для карток вакансій
        for card in soup.select(".l-vacancy"):
            try:
                vacancy = self._parse_card(card)
                if vacancy:
                    vacancies.append(vacancy)
            except Exception as e:
                logger.warning(f"Не вдалося розпарсити картку: {e}")
                continue

        logger.info(f"Сторінка {page}: знайдено {len(vacancies)} вакансій")
        return vacancies

    def _parse_card(self, card) -> VacancyDTO | None:
        title_link = card.select_one("a.vacancy-title, .vt")
        if not title_link:
            return None

        title = title_link.get_text(strip=True)
        link = title_link.get("href", "")
        if link and not link.startswith("http"):
            link = f"https://jobs.dou.ua{link}"

        company_el = card.select_one(".company, .l-vacancy__company a")
        company = company_el.get_text(strip=True) if company_el else ""

        salary_el = card.select_one(".salary, .l-vacancy__salary")
        salary = salary_el.get_text(strip=True) if salary_el else ""

        city_el = card.select_one(".city, .l-vacancy__city")
        city = city_el.get_text(strip=True) if city_el else ""

        date_el = card.select_one(".posted-on, .l-vacancy__date")
        published_at = date_el.get_text(strip=True) if date_el else ""

        return VacancyDTO(
            title=title,
            company=company,
            salary=salary,
            city=city,
            link=link,
            source=self.SOURCE,
            published_at=published_at,
        )
