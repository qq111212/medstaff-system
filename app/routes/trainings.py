"""Раздел «Обучение» (повышение квалификации)."""
from flask import Blueprint, flash, redirect, render_template, request

from ..constants import ADMIN, HR
from ..repositories import employee_repository
from ..security import role_required
from ..services import training_service
from ..validators.forms import validate_training
from ._common import attempt, form_dict

bp = Blueprint('trainings', __name__, url_prefix='/trainings')
office = role_required(ADMIN, HR)


def _page(template, status=200, **ctx):
    return render_template(template, employees=employee_repository.find_not_dismissed(),
                           types=training_service.types(), errors=ctx.pop('errors', []), **ctx), status


@bp.route('')
@office
def index():
    filters = {k: request.args.get(k, '') for k in ('employee_id', 'type_id', 'date_from', 'date_to')}
    return _page('trainings/index.html', title='Обучение', trainings=training_service.list_trainings(filters),
                 filters=filters)


@bp.route('/new')
@office
def new():
    return _page('trainings/form.html', title='Новая запись об обучении',
                 values={'employee_id': request.args.get('employee_id', '')}, is_new=True)


@bp.route('', methods=['POST'])
@office
def create():
    def fail(errors):
        return _page('trainings/form.html', 422, title='Новая запись об обучении', values=form_dict(request.form),
                     is_new=True, errors=errors)
    errors = validate_training(request.form)
    if errors:
        return fail(errors)

    def action():
        training_service.create(request.form)
        flash('Запись об обучении добавлена', 'success')
        return redirect('/trainings')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:training_id>/edit')
@office
def edit(training_id):
    return _page('trainings/form.html', title='Изменение записи об обучении',
                 values=training_service.get(training_id), is_new=False, id=training_id)


@bp.route('/<int:training_id>', methods=['POST'])
@office
def update(training_id):
    training_service.get(training_id)

    def fail(errors):
        return _page('trainings/form.html', 422, title='Изменение записи об обучении',
                     values=form_dict(request.form), is_new=False, id=training_id, errors=errors)
    errors = validate_training(request.form)
    if errors:
        return fail(errors)

    def action():
        training_service.update(training_id, request.form)
        flash('Запись об обучении сохранена', 'success')
        return redirect('/trainings')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:training_id>/delete', methods=['POST'])
@role_required(ADMIN)
def delete(training_id):
    training_service.remove(training_id)
    flash('Запись об обучении удалена', 'success')
    return redirect('/trainings')
