import time
import logging
from dataclasses import dataclass
from typing import List

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


@dataclass
class VacancyDTO:
    """DTO для передачі даних між парсером і БД."""
    title: str
    company: str
    salary: str
    city: str
    link: str
    source: str
    description: str = ""
    published_at: str = ""


class BaseScraper:
    """Базовий клас парсера з rate limiting."""

    BASE_URL = ""
    SOURCE = ""
    REQUEST_DELAY = 2  # секунди між запитами — поважаймо сервер

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "uk-UA,uk;q=0.9,en;q=0.8",
        "Accept": "text/html,application/xhtml+xml",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def fetch(self, url: str) -> BeautifulSoup | None:
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            time.sleep(self.REQUEST_DELAY)
            return BeautifulSoup(response.text, "lxml")
        except requests.RequestException as e:
            logger.error(f"Помилка запиту {url}: {e}")
            return None

    def parse_page(self, page: int) -> List[VacancyDTO]:
        raise NotImplementedError

    def parse_all(self, max_pages: int = 5) -> List[VacancyDTO]:
        all_vacancies = []
        for page in range(1, max_pages + 1):
            logger.info(f"Парсинг сторінки {page}/{max_pages}")
            vacancies = self.parse_page(page)
            if not vacancies:
                break
            all_vacancies.extend(vacancies)
        return all_vacancies
