"""SQL-запросы к таблице employees."""
from ..db import execute, query_all, query_one

SELECT = """
  SELECT e.*, s.name AS status_name, d.name AS department_name, u.login AS user_login
    FROM employees e
    JOIN employee_statuses s ON s.id = e.status_id
    JOIN departments d ON d.id = e.department_id
    LEFT JOIN users u ON u.id = e.user_id"""


def find_all(department_id=None, status_id=None):
    """Фильтры по отделению и статусу выполняются в SQL, текстовый поиск — в сервисе."""
    where, params = [], {}
    if department_id:
        where.append('e.department_id = :department_id')
        params['department_id'] = department_id
    if status_id:
        where.append('e.status_id = :status_id')
        params['status_id'] = status_id
    sql = SELECT + (' WHERE ' + ' AND '.join(where) if where else '') + ' ORDER BY e.personnel_number'
    return query_all(sql, params)


def find_by_id(emp_id):
    return query_one(SELECT + ' WHERE e.id = ?', (emp_id,))


def find_by_user_id(user_id):
    return query_one(SELECT + ' WHERE e.user_id = ?', (user_id,))


def find_by_personnel_number(number):
    return query_one('SELECT * FROM employees WHERE personnel_number = ?', (number,))


def find_by_iin(iin):
    return query_one('SELECT * FROM employees WHERE iin = ?', (iin,))


def find_available_for_shift(today):
    """Работники, которых можно назначить на смену."""
    return query_all(
        SELECT + """
         WHERE e.status_id = 1
           AND e.certificate_expiry >= :today AND e.medical_exam_expiry >= :today
           AND NOT EXISTS (SELECT 1 FROM shifts sh WHERE sh.employee_id = e.id AND sh.status = 'open')
         ORDER BY e.full_name""", {'today': today})


def find_not_dismissed():
    return query_all(SELECT + ' WHERE e.status_id <> 4 ORDER BY e.full_name')


def find_linkable(user_id):
    """Карточки без учетной записи (и привязанная к этому пользователю)."""
    return query_all(SELECT + ' WHERE e.user_id IS NULL OR e.user_id = :user_id ORDER BY e.full_name',
                     {'user_id': user_id or 0})


def insert(emp):
    return execute(
        """INSERT INTO employees (personnel_number, iin, full_name, position, department_id, phone, hire_date,
             status_id, certificate_expiry, medical_exam_expiry, category_expiry)
           VALUES (:personnel_number, :iin, :full_name, :position, :department_id, :phone, :hire_date,
             :status_id, :certificate_expiry, :medical_exam_expiry, :category_expiry)""", emp)


def update(emp_id, emp):
    execute(
        """UPDATE employees SET personnel_number = :personnel_number, iin = :iin, full_name = :full_name,
             position = :position, department_id = :department_id, phone = :phone, hire_date = :hire_date,
             status_id = :status_id, certificate_expiry = :certificate_expiry,
             medical_exam_expiry = :medical_exam_expiry, category_expiry = :category_expiry
           WHERE id = :id""", {**emp, 'id': emp_id})


def set_status(emp_id, status_id):
    execute('UPDATE employees SET status_id = ? WHERE id = ?', (status_id, emp_id))


def link_user(emp_id, user_id):
    execute('UPDATE employees SET user_id = NULL WHERE user_id = ?', (user_id,))
    if emp_id:
        execute('UPDATE employees SET user_id = ? WHERE id = ?', (user_id, emp_id))


def unlink_user(user_id):
    execute('UPDATE employees SET user_id = NULL WHERE user_id = ?', (user_id,))


def remove(emp_id):
    execute('DELETE FROM employees WHERE id = ?', (emp_id,))


def count_related(emp_id):
    return query_one(
        """SELECT (SELECT COUNT(*) FROM shifts WHERE employee_id = :id) AS shifts,
                  (SELECT COUNT(*) FROM trainings WHERE employee_id = :id) AS trainings,
                  (SELECT COUNT(*) FROM absences WHERE employee_id = :id) AS absences""", {'id': emp_id})


def count_by_status():
    return query_all('SELECT status_id, COUNT(*) AS cnt FROM employees GROUP BY status_id')


def statuses():
    return query_all('SELECT * FROM employee_statuses ORDER BY id')


def sync_absence_statuses(today):
    """Статус «Работает»/«Отсутствует» по записям об отсутствиях на дату."""
    execute(
        """UPDATE employees SET status_id = 3
            WHERE status_id = 1
              AND EXISTS (SELECT 1 FROM absences a WHERE a.employee_id = employees.id
                           AND a.date_from <= :today AND a.date_to >= :today)""", {'today': today})
    execute(
        """UPDATE employees SET status_id = 1
            WHERE status_id = 3
              AND EXISTS (SELECT 1 FROM absences a WHERE a.employee_id = employees.id)
              AND NOT EXISTS (SELECT 1 FROM absences a WHERE a.employee_id = employees.id
                               AND a.date_from <= :today AND a.date_to >= :today)""", {'today': today})
