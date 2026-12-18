"""Общие функции тестов: отдельная тестовая база данных и вход под нужной ролью."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app.db import connect  # noqa: E402
from db.init_db import reset_database  # noqa: E402

USERS = {'admin': ('admin', 'Admin123!'), 'hr': ('hr', 'Hr123456!'), 'staff': ('medic1', 'Medic123!')}


def csrf_from(html):
    m = re.search(r'name="_csrf" value="([^"]+)"', html)
    return m.group(1) if m else ''


class Env:
    """Приложение на тестовой базе с демонстрационными данными."""

    def __init__(self, db_path):
        self.db_path = str(db_path)
        conn = connect(self.db_path)
        self.seed = reset_database(conn)
        conn.close()
        self.app = create_app({'DB_PATH': self.db_path, 'TESTING': True})
        self.conn = connect(self.db_path)

    def one(self, sql, params=()):
        return self.conn.execute(sql, params).fetchone()

    def run(self, sql, params=()):
        self.conn.execute(sql, params)

    def client(self):
        return self.app.test_client()

    def login(self, role):
        """Клиент с сессией нужной роли; client.form() отправляет форму с токеном CSRF."""
        c = self.app.test_client()
        page = c.get('/login')
        login, password = USERS[role]
        c.post('/login', data={'_csrf': csrf_from(page.text), 'login': login, 'password': password})
        token = csrf_from(c.get('/profile').text)
        c.form = lambda url, data=None: c.post(url, data={'_csrf': token, **(data or {})})
        return c

    def try_login(self, login, password):
        c = self.app.test_client()
        page = c.get('/login')
        return c, c.post('/login', data={'_csrf': csrf_from(page.text), 'login': login, 'password': password})


@pytest.fixture(scope='module')
def env(tmp_path_factory):
    e = Env(tmp_path_factory.mktemp('db') / 'test.db')
    yield e
    e.conn.close()
