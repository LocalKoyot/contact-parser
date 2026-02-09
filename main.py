#!/usr/bin/env python3
"""
Основной скрипт для запуска парсера с поддержкой .env файла.
Использование: python main.py <start_url>
"""

import sys
import json
import logging
import os
from dotenv import load_dotenv
from src.parser import WebsiteContactParser

# Загружаем переменные окружения из .env файла
load_dotenv()

# Настройка логирования из .env
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_config():
    """Читаем конфигурацию из переменных окружения"""
    return {
        'max_pages': int(os.getenv('MAX_PAGES_TO_CRAWL', 50)),
        'request_delay': float(os.getenv('REQUEST_DELAY', 0.5)),
        'timeout': int(os.getenv('REQUEST_TIMEOUT', 15)),
        'parse_emails': os.getenv('PARSE_EMAILS', 'true').lower() == 'true',
        'parse_phones': os.getenv('PARSE_PHONES', 'true').lower() == 'true',
        'debug_mode': os.getenv('DEBUG_MODE', 'false').lower() == 'true',
    }


def main():
    if len(sys.argv) != 2:
        print("Использование: python main.py <start_url>")
        print("Пример: python main.py https://example.com")
        sys.exit(1)

    start_url = sys.argv[1]
    config = get_config()

    logger.info(f"Запуск парсера для: {start_url}")
    logger.debug(f"Конфигурация: {config}")
    print("=" * 50)

    try:
        # Создаем парсер с настройками из .env
        parser = WebsiteContactParser(
            max_pages=config['max_pages'],
            request_delay=config['request_delay'],
            timeout=config['timeout']
        )

        # Запускаем парсинг
        result = parser.parse(start_url)

        # Фильтруем результаты, если отключены некоторые типы поиска
        if not config['parse_emails']:
            result['emails'] = []
        if not config['parse_phones']:
            result['phones'] = []

        # Выводим результат в формате JSON
        print(json.dumps(result, indent=2, ensure_ascii=False))

        # Статистика
        print("\n" + "=" * 50)
        print(f"Статистика:")
        print(f"  Обработано страниц: {len(parser.visited_urls)}")
        print(f"  Найдено email: {len(result['emails'])}")
        print(f"  Найдено телефонов: {len(result['phones'])}")

        # Сохранение результатов в файлы (опционально)
        if os.getenv('SAVE_JSON_OUTPUT', 'false').lower() == 'true':
            output_file = f"results_{start_url.replace('://', '_').replace('/', '_')}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            logger.info(f"Результаты сохранены в {output_file}")

    except Exception as e:
        logger.error(f"Ошибка: {str(e)}", exc_info=config['debug_mode'])
        sys.exit(1)


if __name__ == "__main__":
    main()
