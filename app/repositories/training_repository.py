"""SQL-запросы к таблицам trainings и training_types."""
from ..db import execute, query_all, query_one

SELECT = """
  SELECT t.*, tt.name AS type_name, e.full_name AS employee_name, e.personnel_number, d.name AS department_name
    FROM trainings t
    JOIN training_types tt ON tt.id = t.type_id
    JOIN employees e ON e.id = t.employee_id
    JOIN departments d ON d.id = e.department_id"""


def find_all(employee_id=None, type_id=None, date_from=None, date_to=None):
    where, params = [], {}
    if employee_id:
        where.append('t.employee_id = :employee_id')
        params['employee_id'] = employee_id
    if type_id:
        where.append('t.type_id = :type_id')
        params['type_id'] = type_id
    if date_from:
        where.append('t.course_date >= :date_from')
        params['date_from'] = date_from
    if date_to:
        where.append('t.course_date <= :date_to')
        params['date_to'] = date_to
    return query_all(SELECT + (' WHERE ' + ' AND '.join(where) if where else '')
                     + ' ORDER BY t.course_date DESC, t.id DESC', params)


def find_by_id(training_id):
    return query_one(SELECT + ' WHERE t.id = ?', (training_id,))


def types():
    return query_all('SELECT * FROM training_types ORDER BY id')


def find_type(type_id):
    return query_one('SELECT * FROM training_types WHERE id = ?', (type_id,))


def insert(tr):
    return execute(
        """INSERT INTO trainings (employee_id, type_id, course_date, hours, cost, provider, next_due_date)
           VALUES (:employee_id, :type_id, :course_date, :hours, :cost, :provider, :next_due_date)""", tr)


def update(training_id, tr):
    execute(
        """UPDATE trainings SET employee_id = :employee_id, type_id = :type_id, course_date = :course_date,
             hours = :hours, cost = :cost, provider = :provider, next_due_date = :next_due_date
           WHERE id = :id""", {**tr, 'id': training_id})


def remove(training_id):
    execute('DELETE FROM trainings WHERE id = ?', (training_id,))
