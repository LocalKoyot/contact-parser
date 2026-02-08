#!/usr/bin/env python3
"""
Основной скрипт для запуска парсера.
Использование: python main.py <start_url>
"""

import sys
import json
import logging
from src.parser import WebsiteContactParser

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def main():
    if len(sys.argv) != 2:
        print("Использование: python main.py <start_url>")
        sys.exit(1)

    start_url = sys.argv[1]

    print(f"Запуск парсера для: {start_url}")
    print("=" * 50)

    try:
        # Создаем парсер с настройками
        parser = WebsiteContactParser(
            max_pages=50,  # Ограничение на количество страниц
            request_delay=0.5,  # Задержка между запросами
            timeout=15  # Таймаут запросов
        )

        # Запускаем парсинг
        result = parser.parse(start_url)

        # Выводим результат в формате JSON
        print(json.dumps(result, indent=2, ensure_ascii=False))

        # Статистика
        print("\n" + "=" * 50)
        print(f"Статистика:")
        print(f"  Обработано страниц: {len(parser.visited_urls)}")
        print(f"  Найдено email: {len(result['emails'])}")
        print(f"  Найдено телефонов: {len(result['phones'])}")

    except Exception as e:
        print(f"Ошибка: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
