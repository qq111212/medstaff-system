"""SQL-запросы к таблице shifts."""
from ..db import execute, query_all, query_one

SELECT = """
  SELECT sh.*, e.full_name AS employee_name, e.personnel_number, e.position, e.user_id AS employee_user_id,
         d.name AS department_name, u.full_name AS created_by_name
    FROM shifts sh
    JOIN employees e ON e.id = sh.employee_id
    JOIN departments d ON d.id = sh.department_id
    JOIN users u ON u.id = sh.created_by"""


def find_all(status=None, department_id=None, employee_id=None, date=None, limit=500):
    where, params = [], {}
    if status:
        where.append('sh.status = :status')
        params['status'] = status
    if department_id:
        where.append('sh.department_id = :department_id')
        params['department_id'] = department_id
    if employee_id:
        where.append('sh.employee_id = :employee_id')
        params['employee_id'] = employee_id
    if date:
        where.append('substr(sh.start_time, 1, 10) = :date')
        params['date'] = date
    params['limit'] = int(limit)
    sql = (SELECT + (' WHERE ' + ' AND '.join(where) if where else '')
           + " ORDER BY sh.status = 'open' DESC, sh.start_time DESC LIMIT :limit")
    return query_all(sql, params)


def find_by_id(shift_id):
    return query_one(SELECT + ' WHERE sh.id = ?', (shift_id,))


def find_open_by_employee(employee_id):
    return query_one("SELECT * FROM shifts WHERE employee_id = ? AND status = 'open'", (employee_id,))


def insert(shift):
    return execute(
        """INSERT INTO shifts (employee_id, department_id, created_by, start_time, shift_type, note, status)
           VALUES (:employee_id, :department_id, :created_by, :start_time, :shift_type, :note, 'open')""",
        {'note': None, **shift})


def close(shift_id, end_time, hours):
    execute("UPDATE shifts SET end_time = ?, hours = ?, status = 'closed' WHERE id = ?", (end_time, hours, shift_id))


def cancel(shift_id, time):
    execute("UPDATE shifts SET end_time = ?, status = 'cancelled' WHERE id = ?", (time, shift_id))


def remove(shift_id):
    execute('DELETE FROM shifts WHERE id = ?', (shift_id,))
