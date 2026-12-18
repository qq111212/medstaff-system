"""Проверка входа и роли на сервере, защита форм от подделки запросов (CSRF)."""
import hmac
import secrets
from functools import wraps

from flask import abort, g, redirect, render_template, request, session

from .constants import ROLE_NAMES
from .repositories import user_repository

SAFE_METHODS = ('GET', 'HEAD', 'OPTIONS')


def load_current_user():
    """Загружает пользователя сессии; заблокированный пользователь сразу теряет доступ."""
    g.user = None
    user_id = session.get('user_id')
    if user_id is None:
        return
    user = user_repository.find_by_id(user_id)
    if not user or not user['is_active']:
        session.clear()
        return
    g.user = {'id': user['id'], 'login': user['login'], 'full_name': user['full_name'],
              'role': user['role'], 'role_name': ROLE_NAMES[user['role']]}


def csrf_protect():
    """Для каждой сессии создается случайный токен; он сверяется при каждом изменяющем запросе."""
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(24)
    if request.method in SAFE_METHODS:
        return None
    sent = request.form.get('_csrf') or request.headers.get('X-CSRF-Token') or ''
    if not hmac.compare_digest(str(sent), session['csrf_token']):
        return render_template('errors/403.html', title='Доступ запрещен',
                               message='Форма устарела или отправлена с другого сайта. '
                                       'Обновите страницу и повторите действие.'), 403
    return None


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.user is None:
            return redirect('/login')
        return view(*args, **kwargs)
    return wrapper


def role_required(*roles):
    """Пропускает только пользователей с одной из указанных ролей, иначе — 403."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if g.user is None:
                return redirect('/login')
            if g.user['role'] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator
