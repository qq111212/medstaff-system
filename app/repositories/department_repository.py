"""SQL-запросы к таблице departments."""
from ..db import execute, query_all, query_one


def find_all():
    return query_all(
        """SELECT d.*,
                  (SELECT COUNT(*) FROM employees e WHERE e.department_id = d.id AND e.status_id <> 4) AS staff_count
             FROM departments d
            ORDER BY d.name""")


def find_by_id(dep_id):
    return query_one('SELECT * FROM departments WHERE id = ?', (dep_id,))


def find_by_name(name):
    return query_one('SELECT * FROM departments WHERE name = ?', (name,))


def insert(dep):
    return execute('INSERT INTO departments (name, head_name, phone, location) VALUES (:name, :head_name, :phone, :location)', dep)


def update(dep_id, dep):
    execute('UPDATE departments SET name = :name, head_name = :head_name, phone = :phone, location = :location WHERE id = :id',
            {**dep, 'id': dep_id})


def remove(dep_id):
    execute('DELETE FROM departments WHERE id = ?', (dep_id,))


def has_related(dep_id):
    return query_one(
        """SELECT 1 AS x FROM employees WHERE department_id = :id
           UNION ALL SELECT 1 FROM shifts WHERE department_id = :id LIMIT 1""", {'id': dep_id}) is not None
