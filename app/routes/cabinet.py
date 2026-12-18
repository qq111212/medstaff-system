"""Личный кабинет медработника."""
from flask import Blueprint, g, render_template

from ..constants import STAFF
from ..repositories import absence_repository, employee_repository, shift_repository, training_repository
from ..security import role_required
from ..services import employee_service
from ..utils.dates import now_string, to_input_datetime

bp = Blueprint('cabinet', __name__)


@bp.route('/cabinet')
@role_required(STAFF)
def show():
    employee_service.sync_statuses()
    employee = employee_repository.find_by_user_id(g.user['id'])
    if not employee:
        return render_template('cabinet.html', title='Мой кабинет', employee=None)
    shifts = shift_repository.find_all(employee_id=employee['id'], limit=8)
    trainings = training_repository.find_all(employee_id=employee['id'])
    return render_template(
        'cabinet.html', title='Мой кабинет', employee=employee,
        open_shift=next((s for s in shifts if s['status'] == 'open'), None),
        shifts=shifts,
        absences=absence_repository.find_all(employee_id=employee['id']),
        last_training=trainings[0] if trainings else None,
        default_end=to_input_datetime(now_string()),
    )
