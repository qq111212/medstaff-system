"""Тест-кейсы 8–13, 29: работники, отделения, целостность базы данных."""
import sqlite3

import pytest


def valid(env):
    return {
        'personnel_number': ' т-015 ', 'iin': '010203450111', 'full_name': '  Сапарова   Асель  Ерлановна ',
        'position': 'Медицинская сестра', 'department_id': env.seed['departments']['Терапевтическое'],
        'hire_date': '2024-03-01', 'status_id': '1', 'certificate_expiry': '2029-05-01',
        'medical_exam_expiry': '2027-05-01', 'category_expiry': '',
    }


def test_tc08_normalization(env):
    """ТК-8: табельный номер приведен к виду Т-015, лишние пробелы в ФИО удалены."""
    assert env.login('admin').form('/employees', valid(env)).status_code == 302
    row = env.one('SELECT * FROM employees WHERE iin = ?', ('010203450111',))
    assert row['personnel_number'] == 'Т-015'
    assert row['full_name'] == 'Сапарова Асель Ерлановна'
    assert row['category_expiry'] is None


def test_tc09_search_and_filter(env):
    """ТК-9: поиск «ТЕРАПЕВТ» без учета регистра и фильтр по статусу «Отсутствует»."""
    admin = env.login('admin')
    res = admin.get('/employees', query_string={'q': 'ТЕРАПЕВТ'}).text
    assert 'Врач-терапевт участковый' in res and 'Врач-хирург' not in res
    absent = admin.get('/employees?status_id=3').text
    assert 'Жумабаев Ерлан Султанович' in absent and 'Ким Елена Викторовна' not in absent


def test_tc10_invalid_fields(env):
    """ТК-10: пустой табельный номер, ИИН из 3 символов, дата приема в будущем."""
    res = env.login('admin').form('/employees', {**valid(env), 'personnel_number': '', 'iin': '123', 'hire_date': '2099-01-01'})
    assert res.status_code == 422
    for msg in ('Укажите табельный номер', 'ИИН должен содержать ровно 12 цифр', 'Дата приема не может быть в будущем'):
        assert msg in res.text
    assert env.one('SELECT COUNT(*) AS c FROM employees WHERE iin = ?', ('123',))['c'] == 0


def test_tc11_duplicate_iin(env):
    """ТК-11: повторный ИИН — «Работник с таким ИИН уже существует»."""
    res = env.login('admin').form('/employees', {**valid(env), 'personnel_number': 'Т-016'})
    assert res.status_code == 422
    assert 'Работник с таким ИИН уже существует' in res.text


def test_tc12_cannot_delete_with_shifts(env):
    """ТК-12: нельзя удалить работника, у которого есть смены."""
    admin = env.login('admin')
    emp_id = env.seed['employees']['ahmetova']
    assert admin.form(f'/employees/{emp_id}/delete').status_code == 302
    assert env.one('SELECT id FROM employees WHERE id = ?', (emp_id,))
    assert 'Нельзя удалить работника' in admin.get(f'/employees/{emp_id}').text


def test_delete_employee_without_records(env):
    emp_id = env.one('SELECT id FROM employees WHERE iin = ?', ('010203450111',))['id']
    env.login('admin').form(f'/employees/{emp_id}/delete')
    assert env.one('SELECT id FROM employees WHERE id = ?', (emp_id,)) is None


def test_employee_card(env):
    page = env.login('admin').get(f'/employees/{env.seed["employees"]["kim"]}').text
    assert 'Ким Елена Викторовна' in page and 'Последние смены' in page and 'Приказ № 214-О' in page


def test_tc13_departments(env):
    """ТК-13: добавление отделения; повторное название отклонено."""
    admin = env.login('admin')
    assert admin.form('/departments', {'name': 'Неврологическое', 'head_name': 'Ахметов А. А.'}).status_code == 302
    dup = admin.form('/departments', {'name': 'Неврологическое'})
    assert dup.status_code == 422 and 'Отделение с таким названием уже существует' in dup.text


def test_cannot_delete_department_with_staff(env):
    dep_id = env.seed['departments']['Терапевтическое']
    env.login('admin').form(f'/departments/{dep_id}/delete')
    assert env.one('SELECT id FROM departments WHERE id = ?', (dep_id,))


def test_tc29_unique_open_shift(env):
    """ТК-29: вторая открытая смена того же работника — нарушение уникального индекса."""
    sql = """INSERT INTO shifts (employee_id, department_id, created_by, start_time, shift_type, status)
             VALUES (?, ?, ?, '2030-01-01 08:00', 'day', 'open')"""
    params = (env.seed['employees']['ivanova'], env.seed['departments']['Хирургическое'], env.seed['hr_id'])
    env.run(sql, params)
    with pytest.raises(sqlite3.IntegrityError, match='UNIQUE'):
        env.run(sql, params)
    env.run("DELETE FROM shifts WHERE start_time = '2030-01-01 08:00'")


def test_tc29_foreign_key(env):
    """ТК-29: внешний ключ блокирует удаление отделения с работниками."""
    with pytest.raises(sqlite3.IntegrityError, match='FOREIGN KEY'):
        env.run('DELETE FROM departments WHERE id = ?', (env.seed['departments']['Приемное'],))


def test_check_constraints(env):
    with pytest.raises(sqlite3.IntegrityError, match='CHECK'):
        env.run("UPDATE employees SET iin = '12ab' WHERE id = ?", (env.seed['employees']['kim'],))
    with pytest.raises(sqlite3.IntegrityError, match='CHECK'):
        env.run("""INSERT INTO shifts (employee_id, department_id, created_by, start_time, end_time, shift_type, status)
                   VALUES (?, ?, ?, '2030-01-02 08:00', '2030-01-01 08:00', 'day', 'closed')""",
                (env.seed['employees']['kim'], env.seed['departments']['Терапевтическое'], env.seed['hr_id']))
