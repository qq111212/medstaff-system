"""Смены и дежурства: назначение, закрытие, отмена."""
import re

from ..constants import STAFF, EmployeeStatus
from ..db import transaction
from ..repositories import department_repository, employee_repository, shift_repository
from ..utils.dates import hours_between, normalize_datetime, now_string, today
from ..utils.errors import AppError
from ..utils.helpers import optional_text, to_id


def list_shifts(filters):
    status = filters.get('status')
    date = filters.get('date') or ''
    return shift_repository.find_all(
        status=status if status in ('open', 'closed', 'cancelled') else None,
        department_id=to_id(filters.get('department_id')),
        employee_id=to_id(filters.get('employee_id')),
        date=date if re.fullmatch(r'\d{4}-\d{2}-\d{2}', date) else None,
    )


def get(shift_id):
    shift = shift_repository.find_by_id(shift_id)
    if not shift:
        raise AppError('Смена не найдена', 404)
    return shift


def available_employees():
    """Работники в статусе «Работает» с действующими документами и без открытой смены."""
    employee_repository.sync_absence_statuses(today())
    return employee_repository.find_available_for_shift(today())


def create(form, user_id):
    """Назначение на смену: проверки и изменения выполняются в одной транзакции."""
    employee_id = int(form['employee_id'])
    department_id = int(form['department_id'])

    with transaction():
        employee = employee_repository.find_by_id(employee_id)
        if not employee:
            raise AppError('Медицинский работник не найден')
        if employee['status_id'] != EmployeeStatus.ACTIVE:
            raise AppError('Работник недоступен для назначения на смену '
                           f'(статус: {employee["status_name"]})')
        now = today()
        if employee['certificate_expiry'] < now:
            raise AppError('Срок сертификата специалиста истек')
        if employee['medical_exam_expiry'] < now:
            raise AppError('Срок медицинского осмотра истек')
        if not department_repository.find_by_id(department_id):
            raise AppError('Отделение не найдено')
        if shift_repository.find_open_by_employee(employee_id):
            raise AppError('У работника уже есть незакрытая смена')

        shift_id = shift_repository.insert({
            'employee_id': employee_id,
            'department_id': department_id,
            'created_by': user_id,
            'start_time': now_string(),
            'shift_type': form['shift_type'],
            'note': optional_text(form.get('note')),
        })
        employee_repository.set_status(employee_id, EmployeeStatus.ON_SHIFT)
    return shift_id


def check_access(shift, user):
    """Медработник может работать только со своей сменой."""
    if user['role'] == STAFF and shift['employee_user_id'] != user['id']:
        raise AppError('Доступ запрещен', 403)


def close(shift_id, form, user):
    """Закрытие смены: время окончания, расчет часов, возврат статуса работника."""
    with transaction():
        shift = get(shift_id)
        check_access(shift, user)
        if shift['status'] != 'open':
            raise AppError('Смена уже закрыта или отменена')
        end_time = normalize_datetime(form.get('end_time'))
        if not end_time:
            raise AppError('Укажите дату и время окончания смены')
        if end_time < shift['start_time']:
            raise AppError('Время окончания смены не может быть раньше начала')
        hours = hours_between(shift['start_time'], end_time)
        shift_repository.close(shift_id, end_time, hours)
        employee_repository.set_status(shift['employee_id'], EmployeeStatus.ACTIVE)
    return hours


def cancel(shift_id):
    """Отмена ошибочно оформленной смены."""
    with transaction():
        shift = get(shift_id)
        if shift['status'] != 'open':
            raise AppError('Отменить можно только открытую смену')
        now = now_string()
        shift_repository.cancel(shift_id, max(now, shift['start_time']))
        employee_repository.set_status(shift['employee_id'], EmployeeStatus.ACTIVE)


def remove(shift_id):
    shift = get(shift_id)
    if shift['status'] == 'open':
        raise AppError('Открытую смену нельзя удалить — закройте или отмените ее')
    shift_repository.remove(shift_id)
