#!/usr/bin/env python3
"""
Основной скрипт для запуска парсера с сохранением в папку results/
"""

import sys
import json
import logging
import os
from datetime import datetime
from dotenv import load_dotenv
from src.parser import WebsiteContactParser

# Загружаем переменные окружения из .env файла
load_dotenv()

# Настройка логирования
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def save_result_to_file(result: dict, start_url: str):
    """
    Сохраняет результат в папку results/ в формате JSON

    Формат имени файла: YYYY-MM-DD_HH-MM-SS_domain.json
    """
    # Создаем папку results/ если её нет
    results_dir = "results"
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
        logger.info(f"Создана папка {results_dir}/")

    # Генерируем имя файла
    from urllib.parse import urlparse
    domain = urlparse(start_url).netloc.replace('.', '_')
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"{timestamp}_{domain}.json"
    filepath = os.path.join(results_dir, filename)

    # Сохраняем в формате ТЗ (только нужные поля)
    tz_result = {
        "url": result["url"],
        "emails": result["emails"],
        "phones": result["phones"]
    }

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(tz_result, f, indent=2, ensure_ascii=False)

    logger.info(f"Результаты сохранены в {filepath}")
    return filepath


def main():
    if len(sys.argv) != 2:
        print("Использование: python main.py <start_url>")
        print("Пример: python main.py https://example.com")
        sys.exit(1)

    start_url = sys.argv[1]

    logger.info(f"Запуск парсера для: {start_url}")
    print("=" * 50)

    try:
        # Настройки из .env
        max_pages = int(os.getenv('MAX_PAGES_TO_CRAWL', 50))
        request_delay = float(os.getenv('REQUEST_DELAY', 0.5))
        timeout = int(os.getenv('REQUEST_TIMEOUT', 15))

        # Создаем парсер
        parser = WebsiteContactParser(
            max_pages=max_pages,
            request_delay=request_delay,
            timeout=timeout
        )

        # Запускаем парсинг
        result = parser.parse(start_url)

        # Выводим результат в формате JSON (соответствует ТЗ)
        tz_result = {
            "url": result["url"],
            "emails": result["emails"],
            "phones": result["phones"]
        }
        print(json.dumps(tz_result, indent=2, ensure_ascii=False))

        # Сохраняем в файл
        filepath = save_result_to_file(result, start_url)

        # Статистика (только в консоль, не в JSON)
        print("\n" + "=" * 50)
        print(f"Статистика:")
        print(f"  Обработано страниц: {len(parser.visited_urls)}")
        print(f"  Найдено email: {len(result['emails'])}")
        print(f"  Найдено телефонов: {len(result['phones'])}")
        print(f"  Результаты сохранены в: {filepath}")

    except Exception as e:
        logger.error(f"Ошибка: {str(e)}")
        print(f"Ошибка: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
