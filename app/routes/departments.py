"""Раздел «Отделения»."""
from flask import Blueprint, flash, redirect, render_template, request

from ..constants import ADMIN, HR
from ..security import role_required
from ..services import department_service
from ..validators.forms import validate_department
from ._common import attempt, flash_redirect, form_dict

bp = Blueprint('departments', __name__, url_prefix='/departments')
office = role_required(ADMIN, HR)


@bp.route('')
@office
def index():
    return render_template('departments/index.html', title='Отделения',
                           departments=department_service.list_departments())


@bp.route('/new')
@office
def new():
    return render_template('departments/form.html', title='Новое отделение', values={}, is_new=True, errors=[])


@bp.route('', methods=['POST'])
@office
def create():
    def fail(errors):
        return render_template('departments/form.html', title='Новое отделение', values=form_dict(request.form),
                               is_new=True, errors=errors), 422
    errors = validate_department(request.form)
    if errors:
        return fail(errors)

    def action():
        department_service.create(request.form)
        flash('Отделение добавлено', 'success')
        return redirect('/departments')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:dep_id>/edit')
@office
def edit(dep_id):
    return render_template('departments/form.html', title='Изменение отделения',
                           values=department_service.get(dep_id), is_new=False, id=dep_id, errors=[])


@bp.route('/<int:dep_id>', methods=['POST'])
@office
def update(dep_id):
    department_service.get(dep_id)

    def fail(errors):
        return render_template('departments/form.html', title='Изменение отделения', values=form_dict(request.form),
                               is_new=False, id=dep_id, errors=errors), 422
    errors = validate_department(request.form)
    if errors:
        return fail(errors)

    def action():
        department_service.update(dep_id, request.form)
        flash('Отделение сохранено', 'success')
        return redirect('/departments')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:dep_id>/delete', methods=['POST'])
@role_required(ADMIN)
def delete(dep_id):
    def action():
        department_service.remove(dep_id)
        flash('Отделение удалено', 'success')
        return redirect('/departments')
    return attempt(action, lambda err: flash_redirect(err, '/departments'))
