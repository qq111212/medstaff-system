"""Пункты бокового меню и роли, которым они доступны (см. матрицу доступа)."""
from .constants import ADMIN, HR, STAFF

MENU = [
    ('/dashboard', 'Главная', 'bi-speedometer2', (ADMIN, HR)),
    ('/cabinet', 'Мой кабинет', 'bi-house-heart', (STAFF,)),
    ('/employees', 'Медработники', 'bi-people', (ADMIN, HR)),
    ('/departments', 'Отделения', 'bi-hospital', (ADMIN, HR)),
    ('/shifts', 'Смены', 'bi-calendar-week', (ADMIN, HR)),
    ('/shifts/my', 'Мои смены', 'bi-calendar-week', (STAFF,)),
    ('/trainings', 'Обучение', 'bi-mortarboard', (ADMIN, HR)),
    ('/absences', 'Отсутствия', 'bi-clipboard2-pulse', (ADMIN, HR)),
    ('/absences/my', 'Мои отсутствия', 'bi-clipboard2-pulse', (STAFF,)),
    ('/reports', 'Отчеты', 'bi-bar-chart-line', (ADMIN, HR)),
    ('/users', 'Пользователи', 'bi-person-gear', (ADMIN,)),
    ('/profile', 'Профиль', 'bi-person-circle', (ADMIN, HR, STAFF)),
]


def menu_for(role, path=''):
    """Пункты меню роли; активным считается самый точный пункт, совпадающий с адресом страницы."""
    items = [{'href': h, 'title': t, 'icon': i, 'active': False} for h, t, i, roles in MENU if role in roles]
    matches = [it for it in items if path == it['href'] or path.startswith(it['href'] + '/')]
    if matches:
        max(matches, key=lambda it: len(it['href']))['active'] = True
    return items


def home_for(role):
    """Стартовая страница после входа."""
    return '/cabinet' if role == STAFF else '/dashboard'
