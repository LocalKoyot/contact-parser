import logging
from typing import Set, Dict, List
from urllib.parse import urlparse, urljoin
from collections import deque
import time

from .network_client import NetworkClient
from .extractors import EmailExtractor, PhoneExtractor
from .link_processor import LinkProcessor
from .validators import validate_url, is_same_domain

logger = logging.getLogger(__name__)


class WebsiteContactParser:
    """Парсер контактов сайта с обходом страниц одного домена"""

    def __init__(
            self,
            max_pages: int = 100,
            request_delay: float = 1.0,
            timeout: int = 10
    ):
        """
        Args:
            max_pages: Максимальное количество страниц для обхода
            request_delay: Задержка между запросами (секунды)
            timeout: Таймаут HTTP-запросов
        """
        self.max_pages = max_pages
        self.request_delay = request_delay
        self.timeout = timeout

        self.network_client = NetworkClient(timeout=timeout)
        self.email_extractor = EmailExtractor()
        self.phone_extractor = PhoneExtractor()
        self.link_processor = LinkProcessor()

        self.visited_urls: Set[str] = set()
        self.all_emails: Set[str] = set()
        self.all_phones: Set[str] = set()

    def parse(self, start_url: str) -> Dict[str, List[str]]:
        """
        Основной метод парсера.

        Args:
            start_url: Начальный URL сайта

        Returns:
            Словарь с результатами в требуемом формате
        """
        # Валидация входного URL
        if not validate_url(start_url):
            raise ValueError(f"Некорректный URL: {start_url}")

        # Сброс состояния
        self.visited_urls.clear()
        self.all_emails.clear()
        self.all_phones.clear()

        base_domain = urlparse(start_url).netloc
        to_visit = deque([start_url])

        logger.info(f"Начало парсинга сайта: {start_url}")
        logger.info(f"Базовый домен: {base_domain}")

        # Обход сайта в ширину (BFS)
        while to_visit and len(self.visited_urls) < self.max_pages:
            current_url = to_visit.popleft()

            if current_url in self.visited_urls:
                continue

            try:
                # Загрузка страницы
                html_content = self.network_client.fetch_page(current_url)
                if not html_content:
                    continue

                # Извлечение контактов
                emails = self.email_extractor.extract(html_content)
                phones = self.phone_extractor.extract(html_content)

                if emails:
                    logger.debug(f"Найдены emails на {current_url}: {emails}")
                    self.all_emails.update(emails)

                if phones:
                    logger.debug(f"Найдены телефоны на {current_url}: {phones}")
                    self.all_phones.update(phones)

                # Поиск и фильтрация ссылок
                links = self.link_processor.extract_links(
                    html_content,
                    current_url
                )

                # Добавляем только ссылки того же домена
                for link in links:
                    if (is_same_domain(link, base_domain) and
                            link not in self.visited_urls and
                            link not in to_visit):
                        to_visit.append(link)

                self.visited_urls.add(current_url)
                logger.info(f"Обработано: {current_url} "
                            f"({len(self.visited_urls)}/{self.max_pages})")

                # Задержка для соблюдения правил вежливости
                time.sleep(self.request_delay)

            except Exception as e:
                logger.error(f"Ошибка при обработке {current_url}: {str(e)}")
                self.visited_urls.add(current_url)
                continue

        # Формирование результата
        return {
            "url": start_url,
            "emails": sorted(list(self.all_emails)),
            "phones": sorted(list(self.all_phones))
        }
