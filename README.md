# Contact Parser

Парсер контактов с веб-сайтов.

### Установка зависимостей

```bash
pip install -r requirements.txt
```
### Запуск парсера через командную строку
Использование: python main.py <start_url>


Пример:
```bash
python main.py https://example.com
```

### Использование как модуль
```
from src.parser import WebsiteContactParser

parser = WebsiteContactParser()
start_url = "https://example.com"
result = parser.parse(start_url)
print(result)
```

## Тестирование
### Установка основных пакетов (модулей)
из корня проекта
```bash
pip install -e .
```
теперь можно запускать тесты из любой директории проекта - классы любого пакета будут доступны во всех других пакетах
### Установка зависимостей (Pytest)
```bash
pip install -r requirements-dev.txt
```
### Запуск тестов
```bash
python -m pytest tests/
```
### Запуск теста парсера
```bash
python -m pytest tests/test_parser.py -v
```
### Запуск теста извлечения email и телефонов из текста
```bash
python -m pytest tests/test_extractors.py -v
```
