import re
from typing import List, Set
import html


class EmailExtractor:
    """Извлечение email адресов из текста"""

    def __init__(self):
        # Комплексное регулярное выражение для email
        self.email_pattern = re.compile(
            r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b',
            re.IGNORECASE
        )

        # Паттерн для mailto ссылок
        self.mailto_pattern = re.compile(
            r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            re.IGNORECASE
        )

    def extract(self, html_content: str) -> Set[str]:
        """Извлекает все email из HTML контента"""
        emails = set()

        # Декодируем HTML сущности
        decoded_content = html.unescape(html_content)

        # Ищем email в тексте
        emails.update(self.email_pattern.findall(decoded_content))

        # Ищем email в mailto ссылках
        emails.update(self.mailto_pattern.findall(decoded_content))

        return emails


class PhoneExtractor:
    """Извлечение телефонных номеров с поддержкой российских форматов"""

    def __init__(self):
        # Паттерны для российских телефонов
        self.phone_patterns = [
            # +7 (XXX) XXX-XX-XX
            re.compile(r'\+\s*7\s*[\(\s-]*\d{3}[\)\s-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}'),
            # 8 (XXX) XXX-XX-XX
            re.compile(r'8\s*[\(\s-]*\d{3}[\)\s-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}'),
            # (XXX) XXX-XX-XX
            re.compile(r'\(\d{3}\)\s*\d{3}[\s-]\d{2}[\s-]\d{2}'),
            # XXX-XX-XX (городские)
            re.compile(r'\b\d{3}[\s-]\d{2}[\s-]\d{2}\b'),
        ]

        # Паттерн для tel ссылок
        self.tel_pattern = re.compile(r'tel:([+\d\s\(\)-]+)')

    def extract(self, html_content: str) -> Set[str]:
        """Извлекает все телефоны из HTML контента"""
        phones = set()
        decoded_content = html.unescape(html_content)

        # Ищем в тексте
        for pattern in self.phone_patterns:
            found = pattern.findall(decoded_content)
            phones.update(self._normalize_phones(found))

        # Ищем в tel ссылках
        tel_matches = self.tel_pattern.findall(decoded_content)
        phones.update(self._normalize_phones(tel_matches))

        return phones

    def _normalize_phones(self, phones: List[str]) -> Set[str]:
        """Нормализует формат телефонов"""
        normalized = set()
        for phone in phones:
            # Удаляем все нецифровые символы, кроме +
            clean = re.sub(r'[^\d+]', '', phone)
            if clean.startswith('8') and len(clean) == 11:
                # Заменяем 8 на +7
                clean = '+7' + clean[1:]
            elif clean.startswith('7') and len(clean) == 11:
                clean = '+' + clean
            elif len(clean) == 10:
                clean = '+7' + clean
            if clean:
                normalized.add(clean)
        return normalized
