"""Вспомогательные функции обработки ввода и форматирования."""
import re


def clean_text(value):
    """Убирает лишние пробелы: «  Иванов   Иван » -> «Иванов Иван»."""
    return re.sub(r'\s+', ' ', str(value or '')).strip()


def optional_text(value):
    """Пустая строка -> None (для необязательных полей)."""
    return clean_text(value) or None


def normalize_personnel_number(value):
    """Табельный номер без пробелов и в верхнем регистре: « т-015 » -> «Т-015»."""
    return re.sub(r'\s+', '', str(value or '')).upper()


def parse_number(value):
    """Число из формы; допускается запятая («85000,50»). None, если это не число."""
    s = re.sub(r'\s+', '', str(value or '')).replace(',', '.')
    if not re.fullmatch(r'-?\d+(\.\d+)?', s):
        return None
    return float(s)


def to_id(value):
    s = str(value or '')
    return int(s) if s.isdigit() else None


def matches_text(fields, query):
    """Текстовый поиск без учета регистра (в том числе для кириллицы)."""
    q = clean_text(query).lower()
    if not q:
        return True
    return any(q in str(f or '').lower() for f in fields)


def format_money(value):
    """85000.5 -> «85 000,5»"""
    n = float(value or 0)
    text = f'{n:,.2f}'.rstrip('0').rstrip('.')
    return text.replace(',', ' ').replace('.', ',')


def format_hours(value):
    """12 -> «12,0»"""
    if value is None:
        return '—'
    return f'{float(value):.1f}'.replace('.', ',')
