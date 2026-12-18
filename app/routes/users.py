"""Раздел «Пользователи» (только администратор)."""
from flask import Blueprint, flash, g, redirect, render_template, request

from ..constants import ADMIN
from ..repositories import employee_repository
from ..security import role_required
from ..services import user_service
from ..validators.forms import validate_user
from ._common import attempt, flash_redirect, form_dict

bp = Blueprint('users', __name__, url_prefix='/users')
admin_only = role_required(ADMIN)


def _form(status=200, user_id=None, **ctx):
    return render_template('users/form.html', employees=employee_repository.find_linkable(user_id),
                           errors=ctx.pop('errors', []), **ctx), status


@bp.route('')
@admin_only
def index():
    return render_template('users/index.html', title='Пользователи', users=user_service.list_users())


@bp.route('/new')
@admin_only
def new():
    return _form(title='Новый пользователь', values={'role': 'staff', 'is_active': 1}, is_new=True)


@bp.route('', methods=['POST'])
@admin_only
def create():
    def fail(errors):
        return _form(422, title='Новый пользователь', values={**form_dict(request.form), 'password': ''},
                     is_new=True, errors=errors)
    errors = validate_user(request.form, is_new=True)
    if errors:
        return fail(errors)

    def action():
        user_service.create(request.form)
        flash('Пользователь создан', 'success')
        return redirect('/users')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:user_id>/edit')
@admin_only
def edit(user_id):
    user = user_service.get(user_id)
    return _form(user_id=user_id, title='Изменение пользователя', values=user, is_new=False, id=user_id)


@bp.route('/<int:user_id>', methods=['POST'])
@admin_only
def update(user_id):
    user = user_service.get(user_id)

    def fail(errors):
        return _form(422, user_id=user_id, title='Изменение пользователя',
                     values={**form_dict(request.form), 'login': user['login'], 'password': ''},
                     is_new=False, id=user_id, errors=errors)
    errors = validate_user(request.form, is_new=False)
    if errors:
        return fail(errors)

    def action():
        user_service.update(user_id, request.form, g.user['id'])
        flash('Данные пользователя сохранены', 'success')
        return redirect('/users')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:user_id>/delete', methods=['POST'])
@admin_only
def delete(user_id):
    def action():
        user_service.remove(user_id, g.user['id'])
        flash('Пользователь удален', 'success')
        return redirect('/users')
    return attempt(action, lambda err: flash_redirect(err, '/users'))
