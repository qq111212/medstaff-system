"""Тест-кейсы 5–7, 20, 27, 28: права доступа и защита."""
import re


def test_tc05_staff_cannot_open_employees(env):
    """ТК-5: медработник открывает «Медработники» — 403."""
    res = env.login('staff').get('/employees')
    assert res.status_code == 403 and 'Доступ запрещен' in res.text


def test_tc06_hr_cannot_open_users(env):
    """ТК-6: кадровик открывает «Пользователи» — 403."""
    assert env.login('hr').get('/users').status_code == 403


def test_tc07_hr_cannot_delete_employee(env):
    """ТК-7: кадровик удаляет работника — 403, запись сохранена."""
    emp_id = env.seed['employees']['bekker']
    assert env.login('hr').form(f'/employees/{emp_id}/delete').status_code == 403
    assert env.one('SELECT id FROM employees WHERE id = ?', (emp_id,))


def test_anonymous_redirected_to_login(env):
    res = env.client().get('/employees')
    assert res.status_code == 302 and res.headers['Location'] == '/login'


def test_menu_depends_on_role(env):
    assert 'href="/users"' not in env.login('hr').get('/dashboard').text
    assert 'href="/users"' in env.login('admin').get('/dashboard').text


def test_tc20_staff_cannot_close_foreign_shift(env):
    """ТК-20: медработник закрывает чужую смену — 403, смена осталась открытой."""
    shift_id = env.one("SELECT id FROM shifts WHERE status = 'open'")['id']
    res = env.login('staff').form(f'/shifts/{shift_id}/close', {'end_time': '2099-01-01T08:00'})
    assert res.status_code == 403
    assert env.one('SELECT status FROM shifts WHERE id = ?', (shift_id,))['status'] == 'open'


def test_bad_id_gives_404(env):
    admin = env.login('admin')
    assert admin.get('/employees/abc').status_code == 404
    assert admin.get('/employees/99999').status_code == 404


def test_tc27_csrf_required(env):
    """ТК-27: запрос без токена CSRF — 403."""
    res = env.login('admin').post('/departments', data={'name': 'Без токена'})
    assert res.status_code == 403
    assert env.one('SELECT id FROM departments WHERE name = ?', ('Без токена',)) is None


def test_tc28_output_is_escaped(env):
    """ТК-28: ФИО «<script>x</script>» выводится как текст."""
    admin = env.login('admin')
    res = admin.form('/employees', {
        'personnel_number': 'Т-900', 'iin': '990101300999', 'full_name': '<script>x</script>', 'position': 'Санитар',
        'department_id': env.seed['departments']['Приемное'], 'hire_date': '2020-01-10', 'status_id': '1',
        'certificate_expiry': '2030-01-01', 'medical_exam_expiry': '2030-01-01'})
    assert res.status_code == 302
    page = admin.get('/employees').text
    assert '<script>x</script>' not in page
    assert '&lt;script&gt;x&lt;/script&gt;' in page


def test_passwords_are_hashed(env):
    for row in env.conn.execute('SELECT password_hash FROM users').fetchall():
        assert re.match(r'^(scrypt|pbkdf2):', row['password_hash'])
