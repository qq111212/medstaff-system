"""Учет повышения квалификации и аттестаций."""
from ..repositories import employee_repository, training_repository
from ..utils.errors import AppError
from ..utils.helpers import optional_text, parse_number, to_id

types = training_repository.types


def list_trainings(filters):
    return training_repository.find_all(
        employee_id=to_id(filters.get('employee_id')),
        type_id=to_id(filters.get('type_id')),
        date_from=filters.get('date_from') or None,
        date_to=filters.get('date_to') or None,
    )


def get(training_id):
    tr = training_repository.find_by_id(training_id)
    if not tr:
        raise AppError('Запись об обучении не найдена', 404)
    return tr


def _prepare(form):
    tr = {
        'employee_id': int(form['employee_id']),
        'type_id': int(form['type_id']),
        'course_date': form['course_date'],
        'hours': int(form['hours']),
        'cost': parse_number(form.get('cost')),
        'provider': optional_text(form.get('provider')),
        'next_due_date': optional_text(form.get('next_due_date')),
    }
    if not employee_repository.find_by_id(tr['employee_id']):
        raise AppError('Медицинский работник не найден')
    if not training_repository.find_type(tr['type_id']):
        raise AppError('Вид обучения не найден')
    return tr


def create(form):
    return training_repository.insert(_prepare(form))


def update(training_id, form):
    get(training_id)
    training_repository.update(training_id, _prepare(form))


def remove(training_id):
    get(training_id)
    training_repository.remove(training_id)
