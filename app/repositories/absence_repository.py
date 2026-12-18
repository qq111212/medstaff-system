"""SQL-запросы к таблице absences."""
from ..db import execute, query_all, query_one

SELECT = """
  SELECT a.*, e.full_name AS employee_name, e.personnel_number, d.name AS department_name,
         CAST(julianday(a.date_to) - julianday(a.date_from) + 1 AS INTEGER) AS days
    FROM absences a
    JOIN employees e ON e.id = a.employee_id
    JOIN departments d ON d.id = e.department_id"""


def find_all(employee_id=None, absence_type=None, date_from=None, date_to=None):
    where, params = [], {}
    if employee_id:
        where.append('a.employee_id = :employee_id')
        params['employee_id'] = employee_id
    if absence_type:
        where.append('a.absence_type = :absence_type')
        params['absence_type'] = absence_type
    if date_from:
        where.append('a.date_to >= :date_from')
        params['date_from'] = date_from
    if date_to:
        where.append('a.date_from <= :date_to')
        params['date_to'] = date_to
    return query_all(SELECT + (' WHERE ' + ' AND '.join(where) if where else '') + ' ORDER BY a.date_from DESC', params)


def find_by_id(absence_id):
    return query_one(SELECT + ' WHERE a.id = ?', (absence_id,))


def find_overlapping(employee_id, date_from, date_to, except_id=None):
    """Пересекающиеся отсутствия того же работника."""
    return query_one(
        """SELECT * FROM absences
            WHERE employee_id = :employee_id AND id <> :except_id
              AND date_from <= :date_to AND date_to >= :date_from""",
        {'employee_id': employee_id, 'date_from': date_from, 'date_to': date_to, 'except_id': except_id or 0})


def insert(a):
    return execute(
        """INSERT INTO absences (employee_id, absence_type, date_from, date_to, document)
           VALUES (:employee_id, :absence_type, :date_from, :date_to, :document)""", a)


def update(absence_id, a):
    execute(
        """UPDATE absences SET employee_id = :employee_id, absence_type = :absence_type, date_from = :date_from,
             date_to = :date_to, document = :document WHERE id = :id""", {**a, 'id': absence_id})


def remove(absence_id):
    execute('DELETE FROM absences WHERE id = ?', (absence_id,))
