"""Отчет по отделениям и расчет коэффициента отсутствия."""
from ..constants import REPORT_DEFAULT_DAYS
from ..repositories import report_repository
from ..utils.dates import add_days, days_between, is_valid_date, today
from ..utils.errors import AppError


def absence_rate(absence_days, staff_count, period_days):
    """K = D / (N × P) × 100; при N = 0 или P = 0 расчет невозможен (None — «нет данных»)."""
    if not staff_count or not period_days:
        return None
    return round(absence_days / (staff_count * period_days) * 100 + 1e-9, 1)


def default_period():
    date_to = today()
    return add_days(date_to, -(REPORT_DEFAULT_DAYS - 1)), date_to


def by_department(date_from=None, date_to=None):
    def_from, def_to = default_period()
    date_from = date_from or def_from
    date_to = date_to or def_to
    if not is_valid_date(date_from) or not is_valid_date(date_to):
        raise AppError('Укажите корректный период')
    if date_from > date_to:
        raise AppError('Дата начала периода не может быть позже даты окончания')

    period_days = days_between(date_from, date_to) + 1
    rows = []
    for r in report_repository.summary_by_department(date_from, date_to):
        r['absence_days'] = round(r['absence_days'])
        r['rate'] = absence_rate(r['absence_days'], r['staff_count'], period_days)
        rows.append(r)
    keys = ('staff_count', 'shifts_count', 'hours', 'absence_days', 'training_cost')
    total = {k: sum(r[k] for r in rows) for k in keys}
    total['rate'] = absence_rate(total['absence_days'], total['staff_count'], period_days)
    return {'date_from': date_from, 'date_to': date_to, 'period_days': period_days, 'rows': rows, 'total': total}
