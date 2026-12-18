"""Тест-кейсы 1–4, 23, 24: авторизация, выход, пользователи."""


def test_tc01_login_admin(env):
    """ТК-1: admin и верный пароль — переход на главную с карточками статусов."""
    c, res = env.try_login('admin', 'Admin123!')
    assert res.status_code == 302 and res.headers['Location'] == '/dashboard'
    page = c.get('/dashboard')
    assert page.status_code == 200
    assert 'Всего работников' in page.text and 'На смене' in page.text


def test_tc02_wrong_password(env):
    """ТК-2: неверный пароль — «Неверный логин или пароль»."""
    _, res = env.try_login('admin', 'wrong-password')
    assert res.status_code == 401
    assert 'Неверный логин или пароль' in res.text


def test_tc02_unknown_login(env):
    """ТК-2: несуществующий логин — то же сообщение."""
    _, res = env.try_login('nobody', 'Admin123!')
    assert 'Неверный логин или пароль' in res.text


def test_tc03_empty_fields(env):
    """ТК-3: пустые поля — «Введите логин и пароль»."""
    _, res = env.try_login('', '')
    assert res.status_code == 400
    assert 'Введите логин и пароль' in res.text


def test_tc04_logout(env):
    """ТК-4: выход — закрытые страницы перенаправляют на вход."""
    c = env.login('admin')
    out = c.form('/logout')
    assert out.headers['Location'] == '/login'
    page = c.get('/dashboard')
    assert page.status_code == 302 and page.headers['Location'] == '/login'


def test_staff_goes_to_cabinet(env):
    _, res = env.try_login('medic1', 'Medic123!')
    assert res.headers['Location'] == '/cabinet'


def test_tc23_create_user(env):
    """ТК-23: пользователь newhr создан, пароль хранится в виде хэша, повторный логин отклонен."""
    admin = env.login('admin')
    data = {'login': 'newhr', 'full_name': 'Новый Кадровик', 'role': 'hr', 'password': 'Password1!', 'is_active': '1'}
    assert admin.form('/users', data).status_code == 302
    row = env.one('SELECT * FROM users WHERE login = ?', ('newhr',))
    assert row['role'] == 'hr'
    assert row['password_hash'] != 'Password1!' and row['password_hash'].startswith(('scrypt:', 'pbkdf2:'))
    dup = admin.form('/users', data)
    assert dup.status_code == 422
    assert 'Пользователь с таким логином уже существует' in dup.text


def test_tc24_block_user(env):
    """ТК-24: блокировка, смена пароля, разблокировка; себя заблокировать нельзя."""
    admin = env.login('admin')
    uid = env.one('SELECT id FROM users WHERE login = ?', ('newhr',))['id']
    admin.form(f'/users/{uid}', {'full_name': 'Новый Кадровик', 'role': 'hr', 'password': 'NewPass123!'})
    assert 'Неверный логин или пароль' in env.try_login('newhr', 'NewPass123!')[1].text
    admin.form(f'/users/{uid}', {'full_name': 'Новый Кадровик', 'role': 'hr', 'is_active': '1'})
    assert env.try_login('newhr', 'NewPass123!')[1].headers['Location'] == '/dashboard'
    admin_id = env.one('SELECT id FROM users WHERE login = ?', ('admin',))['id']
    res = admin.form(f'/users/{admin_id}', {'full_name': 'Жаксыбеков Ерболат Нурланович', 'role': 'admin'})
    assert 'Нельзя заблокировать собственную учетную запись' in res.text


def test_blocked_user_loses_access(env):
    c, _ = env.try_login('newhr', 'NewPass123!')
    env.run('UPDATE users SET is_active = 0 WHERE login = ?', ('newhr',))
    assert c.get('/dashboard').headers['Location'] == '/login'


def test_change_own_password(env):
    hr = env.login('hr')
    bad = hr.form('/profile/password', {'current_password': 'wrong', 'new_password': 'Hr654321!', 'confirm_password': 'Hr654321!'})
    assert 'Текущий пароль указан неверно' in bad.text
    ok = hr.form('/profile/password', {'current_password': 'Hr123456!', 'new_password': 'Hr654321!', 'confirm_password': 'Hr654321!'})
    assert ok.status_code == 302
    assert env.try_login('hr', 'Hr654321!')[1].headers['Location'] == '/dashboard'
