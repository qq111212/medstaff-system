"""Тест-кейсы 21, 22, 25, 26: обучение, отсутствия, отчет, уведомления."""
from app.services.report_service import absence_rate
from app.utils.dates import add_days, today


def test_tc21_cost_with_comma(env):
    """ТК-21: стоимость «85000,50» сохранена как 85000,5."""
    res = env.login('admin').form('/trainings', {
        'employee_id': env.seed['employees']['ahmetova'], 'type_id': '1', 'course_date': '2026-02-10', 'hours': '72',
        'cost': '85000,50', 'provider': 'Учебный центр', 'next_due_date': '2031-02-10'})
    assert res.status_code == 302
    assert env.one("SELECT cost FROM trainings WHERE course_date = '2026-02-10'")['cost'] == 85000.5


def test_tc22_invalid_training(env):
    """ТК-22: стоимость «abc» и следующая дата раньше даты курса — предупреждения."""
    res = env.login('admin').form('/trainings', {
        'employee_id': env.seed['employees']['ahmetova'], 'type_id': '1', 'course_date': '2026-02-10', 'hours': '72',
        'cost': 'abc', 'next_due_date': '2025-01-01'})
    assert res.status_code == 422
    assert 'Стоимость должна быть неотрицательным числом' in res.text
    assert 'Дата следующего обучения должна быть позже даты обучения' in res.text


def test_absence_changes_status(env):
    admin = env.login('admin')
    emp_id = env.seed['employees']['ivanova']
    admin.form('/absences', {'employee_id': emp_id, 'absence_type': 'sick', 'date_from': today(),
                             'date_to': add_days(today(), 3), 'document': 'ЛН № 1'})
    assert env.one('SELECT status_id FROM employees WHERE id = ?', (emp_id,))['status_id'] == 3
    dup = admin.form('/absences', {'employee_id': emp_id, 'absence_type': 'vacation',
                                   'date_from': add_days(today(), 2), 'date_to': add_days(today(), 10)})
    assert 'пересекающееся' in dup.text
    absence = env.one('SELECT id FROM absences WHERE employee_id = ? AND document = ?', (emp_id, 'ЛН № 1'))
    admin.form(f'/absences/{absence["id"]}/delete')
    assert env.one('SELECT status_id FROM employees WHERE id = ?', (emp_id,))['status_id'] == 1


def test_absence_dates_order(env):
    res = env.login('admin').form('/absences', {'employee_id': env.seed['employees']['ivanova'], 'absence_type': 'other',
                                                'date_from': '2026-05-10', 'date_to': '2026-05-01'})
    assert 'Дата окончания не может быть раньше даты начала' in res.text


def test_absence_rate_formula():
    assert absence_rate(8, 2, 90) == 4.4
    assert absence_rate(14, 1, 90) == 15.6
    assert absence_rate(5, 0, 90) is None


def test_tc25_report(env):
    """ТК-25: терапевтическое отделение — 168,0 ч и 4,4 %; пустой период — «нет данных»."""
    env.run("DELETE FROM trainings WHERE course_date = '2026-02-10'")
    admin = env.login('admin')
    res = admin.get('/reports')
    assert res.status_code == 200
    row = next(r for r in res.text.split('<tr>') if '<td>Терапевтическое</td>' in r)
    assert '168,0' in row and '4,4' in row and '85 000' in row
    assert '480,0' in res.text
    assert 'нет данных' in admin.get('/reports?date_from=1990-01-01&date_to=1990-12-31').text


def test_report_bad_period(env):
    res = env.login('admin').get('/reports?date_from=2026-05-10&date_to=2026-05-01')
    assert 'Дата начала периода не может быть позже даты окончания' in res.text


def test_tc26_notifications(env):
    """ТК-26: просрочен медосмотр Оспанова на 5 дней, уволенный работник не выводится."""
    text = env.login('admin').get('/dashboard').text
    assert 'Оспанов Тимур Канатович' in text and 'Просрочено на 5 дн.' in text
    for category in ('Сертификат специалиста', 'Квалификационная категория', 'Следующее обучение'):
        assert category in text
    assert 'Беккер Андрей Иванович' not in text
    order = [text.index(n) for n in ('Оспанов Тимур Канатович', 'Ахметова Айгерим Болатовна', 'Нурланова Динара Асхатовна')]
    assert order == sorted(order)
