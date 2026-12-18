"""Управление учетными записями (только администратор)."""
from ..constants import STAFF
from ..db import transaction
from ..repositories import employee_repository, user_repository
from ..utils.dates import now_string
from ..utils.errors import AppError
from ..utils.helpers import clean_text, to_id
from .auth_service import hash_password


def list_users():
    return user_repository.find_all()


def get(user_id):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise AppError('Пользователь не найден', 404)
    employee = employee_repository.find_by_user_id(user_id)
    return {**user, 'employee_id': employee['id'] if employee else None}


def _link_employee(user_id, role, employee_id):
    emp_id = to_id(employee_id)
    if role == STAFF and emp_id:
        emp = employee_repository.find_by_id(emp_id)
        if not emp:
            raise AppError('Карточка работника не найдена')
        if emp['user_id'] and emp['user_id'] != user_id:
            raise AppError('Эта карточка уже привязана к другой учетной записи')
        employee_repository.link_user(emp_id, user_id)
    else:
        employee_repository.unlink_user(user_id)


def create(form):
    login = clean_text(form.get('login')).lower()
    if user_repository.find_by_login(login):
        raise AppError('Пользователь с таким логином уже существует')
    with transaction():
        user_id = user_repository.insert({
            'login': login,
            'password_hash': hash_password(form.get('password')),
            'full_name': clean_text(form.get('full_name')),
            'role': form.get('role'),
            'is_active': 1 if form.get('is_active') else 0,
            'created_at': now_string(),
        })
        _link_employee(user_id, form.get('role'), form.get('employee_id'))
    return user_id


def update(user_id, form, current_user_id):
    user = get(user_id)
    is_active = 1 if form.get('is_active') else 0
    if user_id == current_user_id and not is_active:
        raise AppError('Нельзя заблокировать собственную учетную запись')
    if user_id == current_user_id and form.get('role') != user['role']:
        raise AppError('Нельзя изменить роль собственной учетной записи')
    with transaction():
        user_repository.update(user_id, {'full_name': clean_text(form.get('full_name')), 'role': form.get('role'),
                                         'is_active': is_active})
        if form.get('password'):
            user_repository.set_password(user_id, hash_password(form.get('password')))
        _link_employee(user_id, form.get('role'), form.get('employee_id'))


def remove(user_id, current_user_id):
    get(user_id)
    if user_id == current_user_id:
        raise AppError('Нельзя удалить собственную учетную запись')
    if user_repository.has_shifts(user_id):
        raise AppError('Нельзя удалить пользователя, который оформлял смены. Заблокируйте учетную запись')
    with transaction():
        employee_repository.unlink_user(user_id)
        user_repository.remove(user_id)
