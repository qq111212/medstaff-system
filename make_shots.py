"""Снимки экрана программы для пояснительной записки.
Запускает сервер с отдельной демонстрационной базой data/screens.db (рабочая база не меняется)
и сохраняет снимки в папку screenshots/."""
import os, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'screenshots'
OUT.mkdir(exist_ok=True)
PORT = '5077'
BASE = f'http://127.0.0.1:{PORT}'

for suffix in ('', '-wal', '-shm'):
    p = ROOT / 'data' / ('screens.db' + suffix)
    if p.exists():
        p.unlink()
env = dict(os.environ, NO_BROWSER='1', PORT=PORT, DB_PATH='data/screens.db')
server = subprocess.Popen([sys.executable, 'run.py'], cwd=ROOT, env=env)

from selenium import webdriver
from selenium.webdriver.common.by import By


def wait_server():
    for _ in range(60):
        try:
            urllib.request.urlopen(BASE + '/login', timeout=1)
            return
        except Exception:
            time.sleep(0.5)
    raise SystemExit('Сервер не запустился')


def make_driver():
    args = ['--headless=new', '--window-size=1280,1024', '--force-device-scale-factor=2', '--hide-scrollbars', '--lang=ru']
    try:
        o = webdriver.EdgeOptions()
        for a in args: o.add_argument(a)
        return webdriver.Edge(options=o)
    except Exception as e:
        print('Edge недоступен, пробую Chrome:', e)
        o = webdriver.ChromeOptions()
        for a in args: o.add_argument(a)
        return webdriver.Chrome(options=o)


JS_SET = """
const [sel, val] = arguments; const el = document.querySelector(sel);
if (el.tagName === 'SELECT') {
  const opt = [...el.options].find(o => o.text.startsWith(val) || o.value === val);
  el.value = opt ? opt.value : el.options[1].value;
} else { el.value = val; }
el.dispatchEvent(new Event('input', {bubbles: true})); el.dispatchEvent(new Event('change', {bubbles: true}));
"""


class Shooter:
    def __init__(self):
        self.d = make_driver()

    def go(self, path):
        self.d.get(BASE + path); time.sleep(0.6)

    def set(self, sel, val):
        self.d.execute_script(JS_SET, sel, val)

    def shot(self, name):
        time.sleep(0.4)
        self.d.execute_script('document.activeElement && document.activeElement.blur(); window.scrollTo(0,0);')
        self.d.save_screenshot(str(OUT / name)); print('сохранен', name)

    def submit(self, text):
        btn = [b for b in self.d.find_elements(By.CSS_SELECTOR, 'main button, form button') if text in b.text][0]
        self.d.execute_script('arguments[0].form && (arguments[0].form.noValidate = true); arguments[0].click();', btn)
        time.sleep(0.8)

    def login(self, login, password):
        self.d.delete_all_cookies(); self.go('/login')
        self.set('#login', login); self.set('#password', password)
        self.submit('Войти')


from datetime import date, timedelta
D = lambda n: (date.today() + timedelta(days=n)).isoformat()

try:
    wait_server()
    s = Shooter()
    s.go('/login'); s.set('#login', 'admin'); s.shot('a01_login.png')
    s.login('admin', 'Admin123!')
    s.go('/dashboard'); s.shot('image11.png')
    s.go('/employees'); s.shot('image12.png')
    s.go('/reports'); s.shot('image14.png')
    s.go('/users'); s.shot('a08_users.png')

    s.login('hr', 'Hr123456!')
    s.go('/employees/new')
    s.set('#personnel_number', 'T-0131'); s.set('#iin', '010203400512')
    s.set('#full_name', 'Абдуллаев Руслан Маратович'); s.set('#position', 'Медицинский брат')
    s.set('#phone', '+7 701 555 12 34'); s.set('#department_id', 'Хирург'); s.set('#hire_date', D(0)); s.set('#certificate_expiry', D(1460)); s.set('#medical_exam_expiry', D(365)); s.shot('a02_employee_form.png')
    s.go('/employees/new'); s.submit('Сохранить'); s.shot('a09_errors.png')
    s.go('/shifts/new')
    s.set('#employee_id', 'Ким Елена Викторовна'); s.set('#note', 'Замена на посту № 2'); s.shot('image13.png')
    s.submit('Назначить на смену')
    s.go('/shifts'); s.shot('a03_shifts.png')
    links = s.d.find_elements(By.CSS_SELECTOR, 'a[href$="/close"]')
    if links:
        s.go(links[0].get_attribute('href').replace(BASE, '')); s.shot('a04_close_shift.png')
    s.go('/absences/new'); s.set('#employee_id', 'Ким'); s.set('#absence_type', 'Отпуск'); s.set('#date_from', D(7)); s.set('#date_to', D(30)); s.set('#document', 'Приказ № 45-о от 18.11.2026')
    s.shot('a05_absence_form.png')
    s.go('/trainings/new'); s.set('#employee_id', 'Ким'); s.set('#type_id', '__'); s.set('#course_date', D(0)); s.set('#next_due_date', D(1095)); s.set('#hours', '36'); s.set('#cost', '45000')
    s.set('#provider', 'Учебный центр повышения квалификации'); s.shot('a06_training_form.png')

    s.login('medic1', 'Medic123!')
    s.go('/cabinet'); s.shot('image15.png')
    s.d.quit()
    print('Готово: снимки в папке', OUT)
finally:
    server.terminate()
