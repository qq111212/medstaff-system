"""Подключение к базе данных SQLite (файл data/medstaff.db)."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import current_app, g


def dict_factory(cursor, row):
    return {col[0]: row[i] for i, col in enumerate(cursor.description)}


def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    # isolation_level=None: транзакции управляются явно (функция transaction)
    conn = sqlite3.connect(path, isolation_level=None)
    conn.row_factory = dict_factory
    conn.execute('PRAGMA journal_mode = WAL')
    # в SQLite внешние ключи нужно включать явно
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def get_db():
    """Одно соединение на запрос (хранится в flask.g)."""
    if 'db' not in g:
        g.db = connect(current_app.config['DB_PATH'])
        g.tx_depth = 0
    return g.db


def close_db(_exc=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def query_all(sql, params=()):
    return get_db().execute(sql, params).fetchall()


def query_one(sql, params=()):
    return get_db().execute(sql, params).fetchone()


def execute(sql, params=()):
    """Выполняет изменение данных и возвращает идентификатор новой строки."""
    return get_db().execute(sql, params).lastrowid


@contextmanager
def transaction():
    """Все изменения внутри блока сохраняются вместе или откатываются при ошибке."""
    db = get_db()
    depth = g.tx_depth
    name = f'sp{depth}'
    db.execute('BEGIN' if depth == 0 else f'SAVEPOINT {name}')
    g.tx_depth = depth + 1
    try:
        yield db
    except BaseException:
        g.tx_depth = depth
        db.execute('ROLLBACK' if depth == 0 else f'ROLLBACK TO {name}')
        if depth:
            db.execute(f'RELEASE {name}')
        raise
    g.tx_depth = depth
    db.execute('COMMIT' if depth == 0 else f'RELEASE {name}')
