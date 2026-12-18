"""Работа с датами по местному времени.

Даты хранятся строками ГГГГ-ММ-ДД, дата и время — ГГГГ-ММ-ДД ЧЧ:ММ.
"""
import re
from datetime import date, datetime, timedelta


def today():
    """Текущая дата (местное время)."""
    return date.today().isoformat()


def now_string():
    """Текущие дата и время до минут."""
    return datetime.now().strftime('%Y-%m-%d %H:%M')


def add_days(value, n):
    return (date.fromisoformat(value[:10]) + timedelta(days=n)).isoformat()


def days_between(a, b):
    """Число дней от a до b (отрицательное, если b раньше a)."""
    return (date.fromisoformat(b[:10]) - date.fromisoformat(a[:10])).days


def is_valid_date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def normalize_datetime(value):
    """Приводит «ГГГГ-ММ-ДДTЧЧ:ММ» (поле datetime-local) к «ГГГГ-ММ-ДД ЧЧ:ММ»; None, если значение неверно."""
    m = re.match(r'^(\d{4}-\d{2}-\d{2})[T ](\d{2}):(\d{2})', str(value or '').strip())
    if not m or not is_valid_date(m.group(1)) or int(m.group(2)) > 23 or int(m.group(3)) > 59:
        return None
    return f'{m.group(1)} {m.group(2)}:{m.group(3)}'


def hours_between(start, end):
    """Продолжительность в часах с округлением до десятых."""
    fmt = '%Y-%m-%d %H:%M'
    delta = datetime.strptime(end, fmt) - datetime.strptime(start, fmt)
    return round(delta.total_seconds() / 3600, 1)


def to_input_datetime(value):
    return value.replace(' ', 'T') if value else ''


def format_date(value):
    """2026-10-31 -> 31.10.2026"""
    if not value:
        return '—'
    y, m, d = str(value)[:10].split('-')
    return f'{d}.{m}.{y}'


def format_datetime(value):
    """2026-10-31 08:03 -> 31.10.2026 08:03"""
    if not value:
        return '—'
    return f'{format_date(value)} {str(value)[11:16]}'
