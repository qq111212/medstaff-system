"""Раздел «Смены»: назначение, закрытие, отмена."""
from flask import Blueprint, flash, g, redirect, render_template, request

from ..constants import ADMIN, HR, STAFF
from ..repositories import employee_repository
from ..security import login_required, role_required
from ..services import department_service, shift_service
from ..utils.dates import now_string, to_input_datetime
from ..utils.helpers import format_hours
from ..validators.forms import validate_shift, validate_shift_close
from ._common import attempt, flash_redirect, form_dict

bp = Blueprint('shifts', __name__, url_prefix='/shifts')
office = role_required(ADMIN, HR)


@bp.route('')
@office
def index():
    filters = {k: request.args.get(k, '') for k in ('status', 'department_id', 'date')}
    return render_template('shifts/index.html', title='Смены', shifts=shift_service.list_shifts(filters),
                           filters=filters, departments=department_service.list_departments(), mine=False)


@bp.route('/my')
@role_required(STAFF)
def my():
    emp = employee_repository.find_by_user_id(g.user['id'])
    shifts = shift_service.list_shifts({'employee_id': emp['id']}) if emp else []
    return render_template('shifts/index.html', title='Мои смены', shifts=shifts, filters={}, departments=[],
                           mine=True, no_employee=emp is None)


def _new_page(status=200, **ctx):
    return render_template('shifts/new.html', title='Назначение на смену',
                           employees=shift_service.available_employees(),
                           departments=department_service.list_departments(), now=now_string(),
                           errors=ctx.pop('errors', []), **ctx), status


@bp.route('/new')
@office
def new():
    return _new_page(values={'shift_type': 'day', 'employee_id': request.args.get('employee_id', '')})


@bp.route('', methods=['POST'])
@office
def create():
    def fail(errors):
        return _new_page(422, values=form_dict(request.form), errors=errors)
    errors = validate_shift(request.form)
    if errors:
        return fail(errors)

    def action():
        shift_service.create(request.form, g.user['id'])
        flash('Работник назначен на смену', 'success')
        return redirect('/shifts')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:shift_id>/close')
@login_required
def close_form(shift_id):
    shift = shift_service.get(shift_id)
    shift_service.check_access(shift, g.user)
    return render_template('shifts/close.html', title='Закрытие смены', shift=shift, errors=[],
                           values={'end_time': to_input_datetime(now_string())})


@bp.route('/<int:shift_id>/close', methods=['POST'])
@login_required
def close(shift_id):
    """Закрыть смену может кадровик, администратор или сам медработник (проверка в сервисе)."""
    back = '/cabinet' if g.user['role'] == STAFF else '/shifts'

    def fail(errors):
        shift = shift_service.get(shift_id)
        shift_service.check_access(shift, g.user)
        return render_template('shifts/close.html', title='Закрытие смены', shift=shift,
                               values=form_dict(request.form), errors=errors), 422
    errors = validate_shift_close(request.form)
    if errors:
        return fail(errors)

    def action():
        hours = shift_service.close(shift_id, request.form, g.user)
        flash(f'Смена закрыта, отработано {format_hours(hours)} ч', 'success')
        return redirect(back)
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:shift_id>/cancel', methods=['POST'])
@office
def cancel(shift_id):
    def action():
        shift_service.cancel(shift_id)
        flash('Смена отменена', 'success')
        return redirect('/shifts')
    return attempt(action, lambda err: flash_redirect(err, '/shifts'))


@bp.route('/<int:shift_id>/delete', methods=['POST'])
@role_required(ADMIN)
def delete(shift_id):
    def action():
        shift_service.remove(shift_id)
        flash('Смена удалена', 'success')
        return redirect('/shifts')
    return attempt(action, lambda err: flash_redirect(err, '/shifts'))
