# Contact Parser

Парсер контактов с веб-сайтов.

### Установка зависимостей

```bash
pip install -r requirements.txt
```
### Запуск парсера

```bash
python main.py https://example.com
```

### Использование как модуль
```
from src.parser import WebsiteContactParser

parser = WebsiteContactParser()
result = parser.parse("https://example.com")
print(result)
```