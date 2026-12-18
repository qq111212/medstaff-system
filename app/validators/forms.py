"""Правила проверки форм всех разделов."""
import re

from ..constants import ABSENCE_TYPES, ROLES, SHIFT_TYPES
from . import Checker, is_iin, is_money, not_future


def validate_login(form):
    c = Checker(form)
    ok = c.value('login') != '' and str(form.get('password') or '') != ''
    c.check('login', ok, 'Введите логин и пароль')
    return c.errors


def validate_password_change(form):
    c = Checker(form)
    c.check('current_password', str(form.get('current_password') or '') != '', 'Введите текущий пароль')
    c.check('new_password', 8 <= len(str(form.get('new_password') or '')) <= 100,
            'Новый пароль должен содержать не менее 8 символов')
    c.check('confirm_password', form.get('confirm_password') == form.get('new_password'), 'Пароли не совпадают')
    return c.errors


def validate_employee(form):
    c = Checker(form)
    number = re.sub(r'\s+', '', str(form.get('personnel_number') or ''))
    if c.check('personnel_number', number != '', 'Укажите табельный номер'):
        c.check('personnel_number', len(number) <= 20, 'Табельный номер не длиннее 20 символов')
    c.check('iin', is_iin(c.value('iin')), 'ИИН должен содержать ровно 12 цифр')
    if c.required('full_name', 'Укажите ФИО'):
        c.max_len('full_name', 150, 'ФИО не длиннее 150 символов')
    c.required('position', 'Укажите должность')
    c.int_range('department_id', 1, 10**9, 'Выберите отделение')
    c.max_len('phone', 30, 'Телефон не длиннее 30 символов')
    if c.date('hire_date', 'Укажите дату приема'):
        c.check('hire_date', not_future(c.value('hire_date')), 'Дата приема не может быть в будущем')
    c.int_range('status_id', 1, 4, 'Выберите статус')
    c.date('certificate_expiry', 'Укажите срок действия сертификата специалиста')
    c.date('medical_exam_expiry', 'Укажите срок действия медицинского осмотра')
    c.date('category_expiry', 'Некорректный срок квалификационной категории', optional=True)
    return c.errors


def validate_department(form):
    c = Checker(form)
    if c.required('name', 'Укажите название отделения'):
        c.max_len('name', 100, 'Название не длиннее 100 символов')
    c.max_len('head_name', 150, 'ФИО заведующего не длиннее 150 символов')
    c.max_len('phone', 30, 'Телефон не длиннее 30 символов')
    c.max_len('location', 150, 'Расположение не длиннее 150 символов')
    return c.errors


def validate_shift(form):
    c = Checker(form)
    c.int_range('employee_id', 1, 10**9, 'Выберите медработника')
    c.int_range('department_id', 1, 10**9, 'Выберите отделение')
    c.one_of('shift_type', SHIFT_TYPES, 'Выберите вид смены')
    c.max_len('note', 300, 'Примечание не длиннее 300 символов')
    return c.errors


def validate_shift_close(form):
    c = Checker(form)
    c.required('end_time', 'Укажите дату и время окончания смены')
    return c.errors


def validate_training(form):
    c = Checker(form)
    c.int_range('employee_id', 1, 10**9, 'Выберите медработника')
    c.int_range('type_id', 1, 10**9, 'Выберите вид обучения')
    c.date('course_date', 'Укажите дату обучения')
    c.int_range('hours', 1, 2000, 'Количество часов — целое число больше нуля')
    c.check('cost', is_money(form.get('cost')), 'Стоимость должна быть неотрицательным числом')
    c.max_len('provider', 150, 'Организация не длиннее 150 символов')
    if c.date('next_due_date', 'Некорректная дата следующего обучения', optional=True):
        nxt, course = c.value('next_due_date'), c.value('course_date')
        c.check('next_due_date', not nxt or c.has_error('course_date') or nxt > course,
                'Дата следующего обучения должна быть позже даты обучения')
    return c.errors


def validate_absence(form):
    c = Checker(form)
    c.int_range('employee_id', 1, 10**9, 'Выберите медработника')
    c.one_of('absence_type', ABSENCE_TYPES, 'Выберите вид отсутствия')
    c.date('date_from', 'Укажите дату начала')
    if c.date('date_to', 'Укажите дату окончания'):
        c.check('date_to', c.has_error('date_from') or c.value('date_to') >= c.value('date_from'),
                'Дата окончания не может быть раньше даты начала')
    c.max_len('document', 150, 'Основание не длиннее 150 символов')
    return c.errors


def validate_user(form, is_new):
    c = Checker(form)
    if is_new:
        c.check('login', re.fullmatch(r'[A-Za-z0-9._-]{3,30}', c.value('login')) is not None,
                'Логин: от 3 до 30 латинских букв, цифр и символов . _ -')
    c.required('full_name', 'Укажите ФИО')
    c.one_of('role', ROLES, 'Выберите роль')
    password = str(form.get('password') or '')
    if is_new or password:
        c.check('password', 8 <= len(password) <= 100, 'Пароль должен содержать не менее 8 символов')
    return c.errors
