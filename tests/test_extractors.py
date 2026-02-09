import sys
import os
from src.extractors import EmailExtractor, PhoneExtractor

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def test_email_extractor_basic():
    extractor = EmailExtractor()
    html = 'Контакты: test@example.com и support@company.org'
    emails = extractor.extract(html)
    assert 'test@example.com' in emails
    assert 'support@company.org' in emails
    print("✓ Базовый тест EmailExtractor пройден")


def test_email_extractor_mailto():
    extractor = EmailExtractor()
    html = 'Связь: <a href="mailto:sales@site.ru">Написать</a>'
    emails = extractor.extract(html)
    assert 'sales@site.ru' in emails
    print("✓ Тест EmailExtractor (mailto) пройден")


def test_phone_extractor_russian_formats():
    extractor = PhoneExtractor()
    # Тестируем различные форматы
    test_html = """
    Тел: +7 (999) 123-45-67
    Еще: 8(999)123-45-67
    Или: 89991234567
    Городской: (999) 123-45-67
    """
    phones = extractor.extract(test_html)
    # Все варианты должны нормализоваться к +79991234567
    assert '+79991234567' in phones
    # Допускаем наличие локального номера '1234567'
    assert len(phones) in [1, 2]
    if len(phones) == 2:
        assert '1234567' in phones
    print("✓ Тест PhoneExtractor (российские форматы) пройден")


def test_phone_extractor_tel_links():
    extractor = PhoneExtractor()
    html = 'Звоните: <a href="tel:+79991234567">Позвонить</a>'
    phones = extractor.extract(html)
    assert '+79991234567' in phones
    print("✓ Тест PhoneExtractor (tel-ссылки) пройден")


def test_extractors_no_contacts():
    email_extractor = EmailExtractor()
    phone_extractor = PhoneExtractor()
    html = 'Текст без контактов'
    assert email_extractor.extract(html) == set()
    assert phone_extractor.extract(html) == set()
    print("✓ Тест на отсутствие контактов пройден")


def test_html_entities():
    extractor = EmailExtractor()
    html = 'Email: test&#64;example.com'
    emails = extractor.extract(html)
    assert 'test@example.com' in emails
    print("✓ Тест обработки HTML-сущностей пройден")


if __name__ == "__main__":
    test_email_extractor_basic()
    test_email_extractor_mailto()
    test_phone_extractor_russian_formats()
    test_phone_extractor_tel_links()
    test_extractors_no_contacts()
    test_html_entities()
    print("\n✅ Все тесты extractors пройдены!")
