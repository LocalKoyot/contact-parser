from typing import Set, List
from urllib.parse import urljoin, urlparse, urldefrag
from bs4 import BeautifulSoup, SoupStrainer


class LinkProcessor:
    """Извлечение и обработка ссылок со страницы"""

    def __init__(self):
        self.link_strainer = SoupStrainer('a')

    def extract_links(
            self,
            html_content: str,
            base_url: str
    ) -> List[str]:
        """
        Извлекает все ссылки со страницы и преобразует их в абсолютные URL

        Args:
            html_content: HTML контент страницы
            base_url: URL страницы для разрешения относительных ссылок

        Returns:
            Список абсолютных URL
        """
        links = set()

        try:
            soup = BeautifulSoup(html_content, 'html.parser')

            for link_tag in soup.find_all('a', href=True):
                href = link_tag.get('href', '').strip()

                # Пропускаем пустые ссылки и якоря
                if not href or href.startswith('#'):
                    continue

                # Удаляем якоря из URL
                href = urldefrag(href)[0]

                # Преобразуем в абсолютный URL
                absolute_url = urljoin(base_url, href)

                # Пропускаем mailto:, tel:, javascript: и т.д.
                parsed = urlparse(absolute_url)
                if not parsed.scheme.startswith('http'):
                    continue

                # Нормализуем URL
                normalized = parsed.geturl()
                links.add(normalized)

        except Exception as e:
            # Если BeautifulSoup не справляется с некорректным HTML,
            # используем простое регулярное выражение как fallback
            import re
            simple_links = re.findall(
                r'href=["\']([^"\']+)["\']',
                html_content,
                re.IGNORECASE
            )
            for href in simple_links:
                try:
                    absolute_url = urljoin(base_url, href)
                    parsed = urlparse(absolute_url)
                    if parsed.scheme.startswith('http'):
                        links.add(parsed.geturl())
                except:
                    continue

        return list(links)
