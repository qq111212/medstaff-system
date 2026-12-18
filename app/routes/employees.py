"""Раздел «Медработники»."""
from flask import Blueprint, flash, redirect, render_template, request

from ..constants import ADMIN, HR, EmployeeStatus
from ..repositories import employee_repository
from ..security import role_required
from ..services import department_service, employee_service
from ..validators.forms import validate_employee
from ._common import attempt, flash_redirect, form_dict

bp = Blueprint('employees', __name__, url_prefix='/employees')
office = role_required(ADMIN, HR)


def _form_page(status=200, **ctx):
    statuses = [s for s in employee_repository.statuses() if s['id'] != EmployeeStatus.ON_SHIFT]
    return render_template('employees/form.html', departments=department_service.list_departments(),
                           statuses=statuses, errors=ctx.pop('errors', []), **ctx), status


@bp.route('')
@office
def index():
    filters = {k: request.args.get(k, '') for k in ('q', 'department_id', 'status_id')}
    return render_template('employees/index.html', title='Медработники', filters=filters,
                           employees=employee_service.list_employees(filters),
                           departments=department_service.list_departments(),
                           statuses=employee_repository.statuses())


@bp.route('/<int:emp_id>')
@office
def show(emp_id):
    return render_template('employees/show.html', title='Карточка работника', **employee_service.card(emp_id))


@bp.route('/new')
@office
def new():
    return _form_page(title='Новый работник', values={'status_id': EmployeeStatus.ACTIVE}, is_new=True)


@bp.route('', methods=['POST'])
@office
def create():
    def fail(errors):
        return _form_page(422, title='Новый работник', values=form_dict(request.form), is_new=True, errors=errors)
    errors = validate_employee(request.form)
    if errors:
        return fail(errors)

    def action():
        emp_id = employee_service.create(request.form)
        flash('Работник добавлен', 'success')
        return redirect(f'/employees/{emp_id}')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:emp_id>/edit')
@office
def edit(emp_id):
    emp = employee_service.get(emp_id)
    return _form_page(title='Изменение данных работника', values=emp, is_new=False, id=emp_id)


@bp.route('/<int:emp_id>', methods=['POST'])
@office
def update(emp_id):
    employee_service.get(emp_id)

    def fail(errors):
        return _form_page(422, title='Изменение данных работника', values=form_dict(request.form), is_new=False,
                          id=emp_id, errors=errors)
    errors = validate_employee(request.form)
    if errors:
        return fail(errors)

    def action():
        employee_service.update(emp_id, request.form)
        flash('Данные работника сохранены', 'success')
        return redirect(f'/employees/{emp_id}')
    return attempt(action, lambda err: fail([{'msg': err.message}]))


@bp.route('/<int:emp_id>/delete', methods=['POST'])
@role_required(ADMIN)
def delete(emp_id):
    def action():
        employee_service.remove(emp_id)
        flash('Работник удален', 'success')
        return redirect('/employees')
    return attempt(action, lambda err: flash_redirect(err, f'/employees/{emp_id}'))
