"""Вход и выход."""
from flask import Blueprint, flash, g, redirect, render_template, request, session

from ..constants import ROLE_NAMES
from ..menu import home_for
from ..services import auth_service
from ..validators.forms import validate_login

bp = Blueprint('auth', __name__)


@bp.route('/login', methods=['GET'])
def login_form():
    if g.user:
        return redirect(home_for(g.user['role']))
    return render_template('auth/login.html', title='Вход', values={}, error=None)


@bp.route('/login', methods=['POST'])
def login():
    values = {'login': request.form.get('login', '')}
    if validate_login(request.form):
        return render_template('auth/login.html', title='Вход', values=values, error='Введите логин и пароль'), 400
    user = auth_service.authenticate(request.form.get('login'), request.form.get('password'))
    if not user:
        return render_template('auth/login.html', title='Вход', values=values, error='Неверный логин или пароль'), 401
    # Новая сессия после входа защищает от подмены идентификатора сессии
    session.clear()
    session.permanent = True
    session['user_id'] = user['id']
    flash(f'Добро пожаловать, {user["full_name"]} ({ROLE_NAMES[user["role"]]})', 'success')
    return redirect(home_for(user['role']))


@bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return redirect('/login')
