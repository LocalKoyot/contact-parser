import sys
import os
from src.parser import WebsiteContactParser

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def test_parser_initialization():
    """Тест инициализации парсера"""
    parser = WebsiteContactParser(max_pages=50)
    assert parser.max_pages == 50
    assert parser.request_delay == 1.0
    print("✓ Тест инициализации пройден")


if __name__ == "__main__":
    test_parser_initialization()
