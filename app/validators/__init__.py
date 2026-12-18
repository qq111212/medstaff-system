"""Проверка данных форм.

Каждая функция validate_* принимает данные формы и возвращает список ошибок
вида {'field': ..., 'msg': ...}. Для каждого поля выводится только первая ошибка.
"""
import re

from ..utils.dates import is_valid_date, today
from ..utils.helpers import parse_number


class Checker:
    def __init__(self, form):
        self.form = form
        self.errors = []
        self._fields = set()

    def value(self, field):
        return str(self.form.get(field) or '').strip()

    def check(self, field, ok, msg):
        """Добавляет ошибку, если условие не выполнено и по полю еще нет ошибки."""
        if field not in self._fields and not ok:
            self.errors.append({'field': field, 'msg': msg})
            self._fields.add(field)
        return ok

    def has_error(self, field):
        return field in self._fields

    # Типовые проверки
    def required(self, field, msg):
        return self.check(field, self.value(field) != '', msg)

    def max_len(self, field, n, msg):
        return self.check(field, len(self.value(field)) <= n, msg)

    def int_range(self, field, lo, hi, msg):
        v = self.value(field)
        return self.check(field, v.isdigit() and lo <= int(v) <= hi, msg)

    def date(self, field, msg, optional=False):
        v = self.value(field)
        return self.check(field, (optional and v == '') or is_valid_date(v), msg)

    def one_of(self, field, values, msg):
        return self.check(field, self.value(field) in values, msg)


def is_money(value):
    n = parse_number(value)
    return n is not None and 0 <= n < 1e10


def is_iin(value):
    return re.fullmatch(r'\d{12}', value or '') is not None


def not_future(value):
    return value <= today()
