from urllib.parse import urlparse
import re


def validate_url(url: str) -> bool:
    """Проверяет корректность URL"""
    try:
        result = urlparse(url)
        return all([result.scheme in ['http', 'https'], result.netloc])
    except:
        return False


def is_same_domain(url: str, base_domain: str) -> bool:
    """Проверяет, принадлежит ли URL тому же домену"""
    try:
        return urlparse(url).netloc == base_domain
    except:
        return False
