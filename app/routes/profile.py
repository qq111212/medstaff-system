"""Профиль пользователя и смена пароля."""
from flask import Blueprint, flash, g, redirect, render_template, request

from ..security import login_required
from ..services import auth_service
from ..validators.forms import validate_password_change
from ._common import attempt

bp = Blueprint('profile', __name__, url_prefix='/profile')


@bp.route('')
@login_required
def show():
    return render_template('profile/index.html', title='Профиль', errors=[])


@bp.route('/password', methods=['POST'])
@login_required
def change_password():
    def fail(errors):
        return render_template('profile/index.html', title='Профиль', errors=errors), 422
    errors = validate_password_change(request.form)
    if errors:
        return fail(errors)

    def action():
        auth_service.change_password(g.user['id'], request.form.get('current_password'),
                                     request.form.get('new_password'))
        flash('Пароль изменен', 'success')
        return redirect('/profile')
    return attempt(action, lambda err: fail([{'msg': err.message}]))
