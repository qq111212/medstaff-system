"""SQL-запросы к таблице users."""
from ..db import execute, query_all, query_one


def find_by_id(user_id):
    return query_one('SELECT * FROM users WHERE id = ?', (user_id,))


def find_by_login(login):
    return query_one('SELECT * FROM users WHERE login = ?', (login,))


def find_active_by_login(login):
    """Только активные (не заблокированные) учетные записи."""
    return query_one('SELECT * FROM users WHERE login = ? AND is_active = 1', (str(login or ''),))


def find_all():
    return query_all(
        """SELECT u.*, e.id AS employee_id, e.full_name AS employee_name
             FROM users u LEFT JOIN employees e ON e.user_id = u.id
            ORDER BY u.role, u.full_name""")


def insert(user):
    return execute(
        """INSERT INTO users (login, password_hash, full_name, role, is_active, created_at)
           VALUES (:login, :password_hash, :full_name, :role, :is_active, :created_at)""", user)


def update(user_id, user):
    execute('UPDATE users SET full_name = :full_name, role = :role, is_active = :is_active WHERE id = :id',
            {**user, 'id': user_id})


def set_password(user_id, password_hash):
    execute('UPDATE users SET password_hash = ? WHERE id = ?', (password_hash, user_id))


def remove(user_id):
    execute('DELETE FROM users WHERE id = ?', (user_id,))


def has_shifts(user_id):
    return query_one('SELECT 1 AS x FROM shifts WHERE created_by = ? LIMIT 1', (user_id,)) is not None
