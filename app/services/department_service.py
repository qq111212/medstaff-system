"""Справочник отделений."""
from ..repositories import department_repository
from ..utils.errors import AppError
from ..utils.helpers import clean_text, optional_text


def list_departments():
    return department_repository.find_all()


def get(dep_id):
    dep = department_repository.find_by_id(dep_id)
    if not dep:
        raise AppError('Отделение не найдено', 404)
    return dep


def _prepare(form):
    return {
        'name': clean_text(form.get('name')),
        'head_name': optional_text(form.get('head_name')),
        'phone': optional_text(form.get('phone')),
        'location': optional_text(form.get('location')),
    }


def _check_unique(name, except_id=None):
    same = department_repository.find_by_name(name)
    if same and same['id'] != except_id:
        raise AppError('Отделение с таким названием уже существует')


def create(form):
    dep = _prepare(form)
    _check_unique(dep['name'])
    return department_repository.insert(dep)


def update(dep_id, form):
    get(dep_id)
    dep = _prepare(form)
    _check_unique(dep['name'], dep_id)
    department_repository.update(dep_id, dep)


def remove(dep_id):
    get(dep_id)
    if department_repository.has_related(dep_id):
        raise AppError('Нельзя удалить отделение, в котором есть работники или смены')
    department_repository.remove(dep_id)
