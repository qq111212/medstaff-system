"""Создание базы данных и демонстрационных данных.

    python db/init_db.py           — создать базу, если ее еще нет
    python db/init_db.py --reset   — удалить базу и создать заново

Демонстрационные даты рассчитываются от текущей даты, поэтому
уведомления о сроках и отчет за 90 дней всегда содержат данные.
"""
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from werkzeug.security import generate_password_hash  # noqa: E402

from app.constants import EMPLOYEE_STATUS_NAMES, TRAINING_TYPES, EmployeeStatus as S  # noqa: E402
from app.utils.dates import add_days, today  # noqa: E402

SCHEMA = (Path(__file__).parent / 'schema.sql').read_text(encoding='utf-8')
TABLES = ['absences', 'trainings', 'training_types', 'shifts', 'employees', 'employee_statuses', 'departments', 'users']


def is_initialized(conn):
    return conn.execute("SELECT 1 AS x FROM sqlite_master WHERE type = 'table' AND name = 'users'").fetchone() is not None


def drop_all(conn):
    conn.execute('PRAGMA foreign_keys = OFF')
    for table in TABLES:
        conn.execute(f'DROP TABLE IF EXISTS {table}')
    conn.execute('PRAGMA foreign_keys = ON')


def seed(conn):
    t = today()
    d = lambda n: add_days(t, n)  # noqa: E731
    created = f'{t} 07:00'
    ins = lambda sql, params=(): conn.execute(sql, params).lastrowid  # noqa: E731

    # Справочники
    for status_id, name in EMPLOYEE_STATUS_NAMES.items():
        ins('INSERT INTO employee_statuses (id, name) VALUES (?, ?)', (status_id, name))
    for name in TRAINING_TYPES:
        ins('INSERT INTO training_types (name) VALUES (?)', (name,))
    type_id = lambda name: conn.execute('SELECT id FROM training_types WHERE name = ?', (name,)).fetchone()['id']  # noqa: E731

    # Пользователи
    def user(login, password, full_name, role):
        return ins('INSERT INTO users (login, password_hash, full_name, role, is_active, created_at) VALUES (?, ?, ?, ?, 1, ?)',
                   (login, generate_password_hash(password), full_name, role, created))
    admin_id = user('admin', 'Admin123!', 'Жаксыбеков Ерболат Нурланович', 'admin')
    hr_id = user('hr', 'Hr123456!', 'Сарсенова Айжан Муратовна', 'hr')
    medic_id = user('medic1', 'Medic123!', 'Ким Елена Викторовна', 'staff')

    # Отделения
    dep = {}
    for name, head, phone, location in [
        ('Терапевтическое', 'Мухамеджанова Гульнара Сериковна', '+7 7172 55-10-01', 'Корпус А, 2 этаж'),
        ('Хирургическое', 'Байжанов Асхат Ермекович', '+7 7172 55-10-02', 'Корпус Б, 3 этаж'),
        ('Кардиологическое', 'Ли Ирина Александровна', '+7 7172 55-10-03', 'Корпус А, 4 этаж'),
        ('Педиатрическое', 'Касымова Сауле Жанатовна', '+7 7172 55-10-04', 'Корпус В, 1 этаж'),
        ('Приемное', 'Омаров Данияр Болатович', '+7 7172 55-10-05', 'Корпус А, 1 этаж'),
    ]:
        dep[name] = ins('INSERT INTO departments (name, head_name, phone, location) VALUES (?, ?, ?, ?)',
                        (name, head, phone, location))

    # Медицинские работники
    emp = {}
    for key, user_id, number, iin, full_name, position, dep_name, phone, hire, status, cert, med, cat in [
        ('ahmetova', None, 'Т-001', '870312450118', 'Ахметова Айгерим Болатовна', 'Врач-терапевт участковый', 'Терапевтическое', '+7 701 111 22 01', d(-2400), S.ACTIVE, d(10), d(135), d(900)),
        ('seitkali', None, 'Т-002', '820507350227', 'Сейткали Нурлан Маратович', 'Врач-хирург', 'Хирургическое', '+7 701 111 22 02', d(-3650), S.ACTIVE, d(590), d(94), d(20)),
        ('kim', medic_id, 'Т-003', '930921450336', 'Ким Елена Викторовна', 'Медицинская сестра', 'Терапевтическое', '+7 701 111 22 03', d(-1500), S.ACTIVE, d(1056), d(162), None),
        ('zhumabaev', None, 'Т-004', '790114300445', 'Жумабаев Ерлан Султанович', 'Врач-кардиолог', 'Кардиологическое', '+7 701 111 22 04', d(-5000), S.ACTIVE, d(552), d(80), d(400)),
        ('ivanova', None, 'Т-005', '750830450554', 'Иванова Ольга Петровна', 'Медицинская сестра', 'Хирургическое', '+7 701 111 22 05', d(-6200), S.ACTIVE, d(303), d(37), None),
        ('nurlanova', None, 'Т-006', '900212450663', 'Нурланова Динара Асхатовна', 'Врач-педиатр', 'Педиатрическое', '+7 701 111 22 06', d(-1900), S.ACTIVE, d(834), d(25), d(700)),
        ('ospanov', None, 'Т-007', '950718350772', 'Оспанов Тимур Канатович', 'Фельдшер', 'Приемное', '+7 701 111 22 07', d(-900), S.ACTIVE, d(626), d(-5), None),
        ('bekker', None, 'Т-008', '680303300881', 'Беккер Андрей Иванович', 'Врач-невролог', 'Кардиологическое', '+7 701 111 22 08', d(-7000), S.DISMISSED, d(-244), d(-263), None),
    ]:
        emp[key] = ins(
            """INSERT INTO employees (user_id, personnel_number, iin, full_name, position, department_id, phone,
                 hire_date, status_id, certificate_expiry, medical_exam_expiry, category_expiry)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, number, iin, full_name, position, dep[dep_name], phone, hire, status, cert, med, cat))

    # Закрытые смены за последние 90 дней (по 12 часов)
    plan = [
        ('ahmetova', 'Терапевтическое', [-85, -79, -71, -64, -50, -36, -15]),
        ('kim', 'Терапевтическое', [-83, -75, -66, -45, -30, -9, -2]),
        ('seitkali', 'Хирургическое', [-88, -77, -65, -52, -41, -27]),
        ('ivanova', 'Хирургическое', [-80, -68, -55, -38, -22, -6]),
        ('zhumabaev', 'Кардиологическое', [-86, -70, -58, -33, -28, -20]),
        ('nurlanova', 'Педиатрическое', [-84, -62, -47, -26, -13]),
        ('ospanov', 'Приемное', [-73, -35, -17]),
    ]
    shift_sql = """INSERT INTO shifts (employee_id, department_id, created_by, start_time, end_time, shift_type, hours, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""
    for key, dep_name, offsets in plan:
        for i, off in enumerate(offsets):
            night = i % 2 == 1
            start = f'{d(off)} {"20:00" if night else "08:00"}'
            end = f'{d(off + 1)} 08:00' if night else f'{d(off)} 20:00'
            ins(shift_sql, (emp[key], dep[dep_name], hr_id, start, end, 'night' if night else 'day', 12, 'closed'))
    # Текущая открытая смена хирурга
    morning = datetime.now().hour >= 8
    ins(shift_sql, (emp['seitkali'], dep['Хирургическое'], hr_id, f'{t} 08:00' if morning else f'{d(-1)} 20:00',
                    None, 'day' if morning else 'night', None, 'open'))
    conn.execute('UPDATE employees SET status_id = ? WHERE id = ?', (S.ON_SHIFT, emp['seitkali']))

    # Обучение
    tr_sql = """INSERT INTO trainings (employee_id, type_id, course_date, hours, cost, provider, next_due_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)"""
    ins(tr_sql, (emp['ahmetova'], type_id('Повышение квалификации'), d(-400), 108, 70000, 'Учебный центр «Медицина»', d(700)))
    ins(tr_sql, (emp['kim'], type_id('Семинар'), d(-75), 24, 85000, 'Учебный центр «Медицина»', d(20)))
    ins(tr_sql, (emp['ivanova'], type_id('Повышение квалификации'), d(-50), 120, 120000, 'Медицинский университет', d(1050)))
    ins(tr_sql, (emp['nurlanova'], type_id('Сертификационный курс'), d(-30), 72, 45000, 'Медицинский университет', d(1800)))

    # Отпуска и больничные
    abs_sql = 'INSERT INTO absences (employee_id, absence_type, date_from, date_to, document) VALUES (?, ?, ?, ?, ?)'
    ins(abs_sql, (emp['kim'], 'vacation', d(-60), d(-53), 'Приказ № 214-О'))
    ins(abs_sql, (emp['kim'], 'sick', d(-230), d(-226), 'Лист нетрудоспособности № 0457'))
    ins(abs_sql, (emp['zhumabaev'], 'vacation', d(-11), d(2), 'Приказ № 301-О'))
    ins(abs_sql, (emp['zhumabaev'], 'sick', d(-40), d(-39), 'Лист нетрудоспособности № 0611'))
    ins(abs_sql, (emp['ospanov'], 'sick', d(-25), d(-23), 'Лист нетрудоспособности № 0632'))
    conn.execute('UPDATE employees SET status_id = ? WHERE id = ?', (S.ABSENT, emp['zhumabaev']))

    return {'admin_id': admin_id, 'hr_id': hr_id, 'medic_id': medic_id, 'employees': emp, 'departments': dep}


def initialize(conn):
    """Создает таблицы и демонстрационные данные в одной транзакции."""
    conn.execute('BEGIN')
    try:
        for statement in SCHEMA.split(';'):
            if statement.strip():
                conn.execute(statement)
        result = seed(conn)
        conn.execute('COMMIT')
        return result
    except BaseException:
        conn.execute('ROLLBACK')
        raise


def reset_database(conn):
    drop_all(conn)
    return initialize(conn)


def main():
    from app.config import Config
    from app.db import connect
    path = Path(Config.DB_PATH)
    if '--reset' in sys.argv:
        for suffix in ('', '-wal', '-shm'):
            Path(str(path) + suffix).unlink(missing_ok=True)
    conn = connect(str(path))
    if is_initialized(conn):
        print(f'База данных уже создана: {path}')
        print('Чтобы пересоздать ее с демонстрационными данными, выполните: python db/init_db.py --reset')
    else:
        initialize(conn)
        print(f'База данных создана: {path}')
        print('Учетные записи: admin / Admin123!, hr / Hr123456!, medic1 / Medic123!')
    conn.close()


if __name__ == '__main__':
    main()
