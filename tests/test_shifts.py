"""Тест-кейсы 14–19, 30: назначение и закрытие смен."""
from app.utils.dates import add_days, today


def status(env, emp_id):
    return env.one('SELECT status_id FROM employees WHERE id = ?', (emp_id,))['status_id']


def kim_open(env):
    return env.one("SELECT * FROM shifts WHERE employee_id = ? AND status = 'open'", (env.seed['employees']['kim'],))


def shift_form(env, emp, dep, shift_type='day', **extra):
    return {'employee_id': env.seed['employees'][emp], 'department_id': env.seed['departments'][dep],
            'shift_type': shift_type, **extra}


def test_only_eligible_in_list(env):
    page = env.login('hr').get('/shifts/new').text
    assert 'Ким Елена Викторовна' in page
    assert 'Оспанов Тимур Канатович' not in page   # просрочен медосмотр
    assert 'Жумабаев Ерлан Султанович' not in page  # в отпуске
    assert 'Сейткали Нурлан Маратович' not in page  # уже на смене


def test_tc14_assign(env):
    """ТК-14: работник «Работает» с действующими документами — смена создана, статус «На смене»."""
    res = env.login('hr').form('/shifts', shift_form(env, 'kim', 'Терапевтическое', note='Пост № 2'))
    assert res.status_code == 302
    shift = kim_open(env)
    assert shift and shift['start_time'][:10] == today() and shift['note'] == 'Пост № 2'
    assert status(env, env.seed['employees']['kim']) == 2


def test_tc15_absent(env):
    """ТК-15: работник в отпуске — «Работник недоступен для назначения на смену»."""
    res = env.login('hr').form('/shifts', shift_form(env, 'zhumabaev', 'Кардиологическое'))
    assert res.status_code == 422 and 'Работник недоступен для назначения на смену' in res.text


def test_tc16_expired_medical_exam(env):
    """ТК-16: просроченный медосмотр — «Срок медицинского осмотра истек»."""
    res = env.login('hr').form('/shifts', shift_form(env, 'ospanov', 'Приемное', 'night'))
    assert 'Срок медицинского осмотра истек' in res.text


def test_tc16_open_shift(env):
    """ТК-16: открытая смена — «У работника уже есть незакрытая смена»."""
    kim = env.seed['employees']['kim']
    env.run('UPDATE employees SET status_id = 1 WHERE id = ?', (kim,))  # имитация рассогласования статуса
    res = env.login('hr').form('/shifts', shift_form(env, 'kim', 'Терапевтическое'))
    assert 'У работника уже есть незакрытая смена' in res.text
    env.run('UPDATE employees SET status_id = 2 WHERE id = ?', (kim,))


def test_expired_certificate(env):
    env.run('UPDATE employees SET certificate_expiry = ? WHERE id = ?', (add_days(today(), -1), env.seed['employees']['nurlanova']))
    res = env.login('hr').form('/shifts', shift_form(env, 'nurlanova', 'Педиатрическое'))
    assert 'Срок сертификата специалиста истек' in res.text


def test_tc17_end_before_start(env):
    """ТК-17: время окончания раньше начала — предупреждение."""
    shift = kim_open(env)
    res = env.login('hr').form(f'/shifts/{shift["id"]}/close', {'end_time': f'{add_days(today(), -1)}T08:00'})
    assert res.status_code == 422
    assert 'Время окончания смены не может быть раньше начала' in res.text
    assert kim_open(env)


def test_tc18_tc19_staff_closes_own_shift(env):
    """ТК-18, ТК-19: медработник закрывает свою смену — 12,0 ч, статус «Работает»."""
    shift = kim_open(env)
    env.run('UPDATE shifts SET start_time = ? WHERE id = ?', (f'{today()} 08:00', shift['id']))
    staff = env.login('staff')
    res = staff.form(f'/shifts/{shift["id"]}/close', {'end_time': f'{today()}T20:00'})
    assert res.status_code == 302 and res.headers['Location'] == '/cabinet'
    closed = env.one('SELECT * FROM shifts WHERE id = ?', (shift['id'],))
    assert closed['status'] == 'closed' and closed['hours'] == 12
    assert status(env, env.seed['employees']['kim']) == 1
    cabinet = staff.get('/cabinet').text
    assert 'Смена закрыта, отработано 12,0 ч' in cabinet
    assert 'Мои отсутствия' in cabinet and 'Отпуск' in cabinet


def test_cancel_shift(env):
    hr = env.login('hr')
    hr.form('/shifts', shift_form(env, 'ivanova', 'Хирургическое', 'night'))
    ivanova = env.seed['employees']['ivanova']
    shift = env.one("SELECT * FROM shifts WHERE employee_id = ? AND status = 'open'", (ivanova,))
    hr.form(f'/shifts/{shift["id"]}/cancel')
    assert env.one('SELECT status FROM shifts WHERE id = ?', (shift['id'],))['status'] == 'cancelled'
    assert status(env, ivanova) == 1


def test_tc30_filter(env):
    """ТК-30: фильтр по статусу «Открыта», отделению и дате."""
    hr = env.login('hr')
    dep = env.seed['departments']['Хирургическое']
    page = hr.get(f'/shifts?status=open&department_id={dep}').text
    assert 'Сейткали Нурлан Маратович' in page and 'Ким Елена Викторовна' not in page
    by_date = hr.get(f'/shifts?date={add_days(today(), -2)}').text
    assert 'Ким Елена Викторовна' in by_date and 'Нурланова Динара Асхатовна' not in by_date
