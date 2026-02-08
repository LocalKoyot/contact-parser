import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class NetworkClient:
    """HTTP-клиент с повторными попытками и обработкой ошибок"""

    def __init__(
            self,
            timeout: int = 10,
            max_retries: int = 3,
            user_agent: str = None
    ):
        self.timeout = timeout
        self.session = self._create_session(max_retries)

        # Стандартный User-Agent
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/91.0.4472.124 Safari/537.36"
        )

    def _create_session(self, max_retries: int) -> requests.Session:
        """Создает сессию с политикой повторных попыток"""
        session = requests.Session()

        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=0.5,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["GET", "HEAD"]
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def fetch_page(self, url: str) -> Optional[str]:
        """
        Загружает страницу по URL с обработкой ошибок

        Returns:
            HTML контент или None при ошибке
        """
        headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
        }

        try:
            response = self.session.get(
                url,
                headers=headers,
                timeout=self.timeout,
                allow_redirects=True
            )
            response.raise_for_status()

            # Проверяем Content-Type
            content_type = response.headers.get('Content-Type', '')
            if 'text/html' not in content_type:
                logger.warning(f"Не HTML контент: {url} ({content_type})")
                return None

            # Определяем кодировку
            encoding = response.encoding
            if not encoding or encoding.lower() == 'iso-8859-1':
                # Пробуем определить кодировку из заголовков или контента
                import chardet
                detected = chardet.detect(response.content)
                encoding = detected['encoding'] or 'utf-8'

            return response.content.decode(encoding, errors='replace')

        except requests.exceptions.Timeout:
            logger.error(f"Таймаут при загрузке: {url}")
        except requests.exceptions.TooManyRedirects:
            logger.error(f"Слишком много редиректов: {url}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка сети для {url}: {str(e)}")
        except Exception as e:
            logger.error(f"Неожиданная ошибка для {url}: {str(e)}")

        return None
