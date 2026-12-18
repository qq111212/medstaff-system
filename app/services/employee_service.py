"""Медицинские работники."""
from ..constants import EmployeeStatus
from ..repositories import (absence_repository, department_repository, employee_repository,
                            shift_repository, training_repository)
from ..utils.dates import today
from ..utils.errors import AppError
from ..utils.helpers import clean_text, matches_text, normalize_personnel_number, optional_text, to_id


def sync_statuses():
    """Статус «Отсутствует» выставляется и снимается по записям об отсутствиях."""
    employee_repository.sync_absence_statuses(today())


def list_employees(filters):
    sync_statuses()
    rows = employee_repository.find_all(to_id(filters.get('department_id')), to_id(filters.get('status_id')))
    # Поиск без учета регистра выполняется в коде: LIKE в SQLite не понижает регистр кириллицы
    return [e for e in rows
            if matches_text([e['full_name'], e['position'], e['personnel_number'], e['iin']], filters.get('q'))]


def get(emp_id):
    emp = employee_repository.find_by_id(emp_id)
    if not emp:
        raise AppError('Медицинский работник не найден', 404)
    return emp


def card(emp_id):
    """Карточка: работник и его история."""
    return {
        'employee': get(emp_id),
        'shifts': shift_repository.find_all(employee_id=emp_id, limit=10),
        'trainings': training_repository.find_all(employee_id=emp_id),
        'absences': absence_repository.find_all(employee_id=emp_id),
    }


def _prepare(form):
    return {
        'personnel_number': normalize_personnel_number(form.get('personnel_number')),
        'iin': str(form.get('iin') or '').strip(),
        'full_name': clean_text(form.get('full_name')),
        'position': clean_text(form.get('position')),
        'department_id': int(form.get('department_id')),
        'phone': optional_text(form.get('phone')),
        'hire_date': form.get('hire_date'),
        'status_id': int(form.get('status_id')),
        'certificate_expiry': form.get('certificate_expiry'),
        'medical_exam_expiry': form.get('medical_exam_expiry'),
        'category_expiry': optional_text(form.get('category_expiry')),
    }


def _check_rules(emp, except_id=None):
    if not department_repository.find_by_id(emp['department_id']):
        raise AppError('Отделение не найдено')
    by_number = employee_repository.find_by_personnel_number(emp['personnel_number'])
    if by_number and by_number['id'] != except_id:
        raise AppError('Работник с таким табельным номером уже существует')
    by_iin = employee_repository.find_by_iin(emp['iin'])
    if by_iin and by_iin['id'] != except_id:
        raise AppError('Работник с таким ИИН уже существует')


def create(form):
    emp = _prepare(form)
    if emp['status_id'] == EmployeeStatus.ON_SHIFT:
        emp['status_id'] = EmployeeStatus.ACTIVE
    _check_rules(emp)
    return employee_repository.insert(emp)


def update(emp_id, form):
    current = get(emp_id)
    emp = _prepare(form)
    _check_rules(emp, emp_id)
    if shift_repository.find_open_by_employee(emp_id):
        # Пока смена открыта, статус «На смене» меняется только закрытием или отменой смены
        if emp['status_id'] not in (EmployeeStatus.ON_SHIFT, current['status_id']):
            raise AppError('У работника открыта смена — сначала закройте или отмените ее')
        emp['status_id'] = EmployeeStatus.ON_SHIFT
    elif emp['status_id'] == EmployeeStatus.ON_SHIFT:
        emp['status_id'] = (EmployeeStatus.ACTIVE if current['status_id'] == EmployeeStatus.ON_SHIFT
                            else current['status_id'])
    employee_repository.update(emp_id, emp)


def remove(emp_id):
    get(emp_id)
    rel = employee_repository.count_related(emp_id)
    if rel['shifts'] > 0:
        raise AppError('Нельзя удалить работника, по которому есть смены. Переведите его в статус «Уволен»')
    if rel['trainings'] > 0 or rel['absences'] > 0:
        raise AppError('Нельзя удалить работника, по которому есть записи об обучении или отсутствиях. '
                       'Переведите его в статус «Уволен»')
    employee_repository.remove(emp_id)


def status_counts():
    sync_statuses()
    counts = {'total': 0, **{s: 0 for s in (1, 2, 3, 4)}}
    for row in employee_repository.count_by_status():
        counts[row['status_id']] = row['cnt']
        counts['total'] += row['cnt']
    return counts
