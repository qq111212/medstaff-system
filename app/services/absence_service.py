"""Учет отпусков, больничных и иных отсутствий."""
from ..constants import EmployeeStatus
from ..db import transaction
from ..repositories import absence_repository, employee_repository
from ..utils.dates import today
from ..utils.errors import AppError
from ..utils.helpers import optional_text, to_id


def list_absences(filters):
    absence_type = filters.get('absence_type')
    return absence_repository.find_all(
        employee_id=to_id(filters.get('employee_id')),
        absence_type=absence_type if absence_type in ('vacation', 'sick', 'other') else None,
        date_from=filters.get('date_from') or None,
        date_to=filters.get('date_to') or None,
    )


def get(absence_id):
    a = absence_repository.find_by_id(absence_id)
    if not a:
        raise AppError('Запись об отсутствии не найдена', 404)
    return a


def _prepare(form, except_id=None):
    a = {
        'employee_id': int(form['employee_id']),
        'absence_type': form['absence_type'],
        'date_from': form['date_from'],
        'date_to': form['date_to'],
        'document': optional_text(form.get('document')),
    }
    emp = employee_repository.find_by_id(a['employee_id'])
    if not emp:
        raise AppError('Медицинский работник не найден')
    if absence_repository.find_overlapping(a['employee_id'], a['date_from'], a['date_to'], except_id):
        raise AppError('У работника уже есть отсутствие, пересекающееся с этими датами')
    now = today()
    if emp['status_id'] == EmployeeStatus.ON_SHIFT and a['date_from'] <= now <= a['date_to']:
        raise AppError('Работник сейчас на смене — сначала закройте смену')
    return a


def _refresh_status(employee_id):
    """После изменения отсутствий пересчитывается статус «Работает»/«Отсутствует»."""
    employee_repository.sync_absence_statuses(today())
    emp = employee_repository.find_by_id(employee_id)
    current = absence_repository.find_all(employee_id=employee_id, date_from=today(), date_to=today())
    if emp and emp['status_id'] == EmployeeStatus.ABSENT and not current:
        employee_repository.set_status(employee_id, EmployeeStatus.ACTIVE)


def create(form):
    with transaction():
        a = _prepare(form)
        absence_id = absence_repository.insert(a)
        _refresh_status(a['employee_id'])
    return absence_id


def update(absence_id, form):
    with transaction():
        old = get(absence_id)
        a = _prepare(form, absence_id)
        absence_repository.update(absence_id, a)
        _refresh_status(old['employee_id'])
        if a['employee_id'] != old['employee_id']:
            _refresh_status(a['employee_id'])


def remove(absence_id):
    with transaction():
        old = get(absence_id)
        absence_repository.remove(absence_id)
        _refresh_status(old['employee_id'])
