"""Раздел «Отсутствия» (отпуска и больничные)."""
from flask import Blueprint, flash, g, redirect, render_template, request

from ..constants import ADMIN, HR, STAFF
from ..repositories import employee_repository
from ..security import role_required
from ..services import absence_service
from ..validators.forms import validate_absence
from ._common import attempt, form_dict

bp = Blueprint('absences', __name__, url_prefix='/absences')
office = role_required(ADMIN, HR)


def _page(template, status=200, **ctx):
    return render_template(template, employees=employee_repository.find_not_dismissed(),
                           errors=ctx.pop('errors', []), **ctx), status


@bp.route('')
@office
def index():
    filters = {k: request.args.get(k, '') for k in ('employee_id', 'absence_type', 'date_from', 'date_to')}
    return _page('absences/index.html', title='Отсутствия', absences=absence_service.list_absences(filters),
                 filters=filters, mine=False)


@bp.route('/my')
@role_required(STAFF)
def my():
    emp = employee_repository.find_by_user_id(g.user['id'])
    absences = absence_service.list_absences({'employee_id': emp['id']}) if emp else []
    return render_template('absences/index.html', title='Мои отсутствия', absences=absences, filters={},
                           employees=[], mine=True, no_employee=emp is None)


@bp.route('/new')
@office
def new():
    return _page('absences/form.html', title='Новое отсутствие', is_new=True,
                 values={'absence_type': 'vacation', 'employee_id': request.args.get('employee_id', '')})


@bp.route('', methods=['POST'])
@office
def create():
    def fail(errors):
        return _page('absences/form.html', 422, title='Новое отсутствие', values=form_dict(request.form),
                     is_new=True, errors=errors)
    errors = validate_absence(request.form)
    if errors:
        return fail(errors)

    def action():
        absence_service.create(request.form)
        flash('Отсутствие добавлено', 'success')
        return redirect('/absences')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:absence_id>/edit')
@office
def edit(absence_id):
    return _page('absences/form.html', title='Изменение отсутствия', values=absence_service.get(absence_id),
                 is_new=False, id=absence_id)


@bp.route('/<int:absence_id>', methods=['POST'])
@office
def update(absence_id):
    absence_service.get(absence_id)

    def fail(errors):
        return _page('absences/form.html', 422, title='Изменение отсутствия', values=form_dict(request.form),
                     is_new=False, id=absence_id, errors=errors)
    errors = validate_absence(request.form)
    if errors:
        return fail(errors)

    def action():
        absence_service.update(absence_id, request.form)
        flash('Отсутствие сохранено', 'success')
        return redirect('/absences')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:absence_id>/delete', methods=['POST'])
@role_required(ADMIN)
def delete(absence_id):
    absence_service.remove(absence_id)
    flash('Отсутствие удалено', 'success')
    return redirect('/absences')
