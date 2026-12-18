"""Замер времени ответа страниц на отдельной базе data/perf.db с 1000 работниками и 10 000 смен.
Запуск: venv\\Scripts\\python tools/perf_check.py"""
import os, random, sqlite3, statistics, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DB = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data" / "perf.db")
sys.path.insert(0, str(ROOT))
for s in ('', '-wal', '-shm'):
    Path(DB + s).unlink(missing_ok=True)
os.environ['DB_PATH'] = DB
from app.db import connect
from db.init_db import reset_database
conn = connect(DB); reset_database(conn)
random.seed(1)
deps = [r['id'] for r in conn.execute('SELECT id FROM departments')]
conn.execute('BEGIN')
for i in range(1000 - conn.execute('SELECT COUNT(*) AS n FROM employees').fetchone()['n']):
    conn.execute("""INSERT INTO employees (personnel_number, iin, full_name, position, department_id, hire_date, status_id,
        certificate_expiry, medical_exam_expiry) VALUES (?,?,?,?,?,?,1,?,?)""",
        (f'P-{i:04d}', f'{900000000000 + i}', f'Тестов Работник {i:04d}', 'Медицинская сестра', random.choice(deps),
         '2020-01-01', '2029-01-01', '2028-01-01'))
emps = [r['id'] for r in conn.execute('SELECT id FROM employees')]
n = 10000 - conn.execute('SELECT COUNT(*) AS n FROM shifts').fetchone()['n']
for k in range(n):
    d = 1 + k % 365
    conn.execute("""INSERT INTO shifts (employee_id, department_id, created_by, start_time, end_time, shift_type, hours, status)
        VALUES (?,?,1,date('now', ?) || ' 08:00', date('now', ?) || ' 20:00','day',12,'closed')""",
        (random.choice(emps), random.choice(deps), f'-{d} days', f'-{d} days'))
conn.execute('COMMIT'); conn.close()

from app import create_app
app = create_app({'DB_PATH': DB, 'TESTING': True})
c = app.test_client()
with c.session_transaction():
    pass
page = c.get('/login').get_data(as_text=True)
import re
tok = re.search(r'name="_csrf" value="([^"]+)"', page).group(1)
c.post('/login', data={'login': 'admin', 'password': 'Admin123!', '_csrf': tok})
urls = ['/dashboard', '/employees', '/employees?q=0500', '/shifts', '/reports', '/trainings', '/absences']
print('Работников:', 1000, ' смен:', 10000)
for u in urls:
    times = []
    for _ in range(5):
        t = time.perf_counter(); r = c.get(u); times.append((time.perf_counter() - t) * 1000)
        assert r.status_code == 200, (u, r.status_code)
    print(f'{u:22s} медиана {statistics.median(times):7.1f} мс, максимум {max(times):7.1f} мс')
