"""Главная страница: дежурная доска по статусам и сроки, требующие внимания."""
from flask import Blueprint, render_template

from ..constants import ADMIN, HR, EmployeeStatus
from ..repositories import employee_repository
from ..security import role_required
from ..services import employee_service, notification_service
from ..utils.dates import today

bp = Blueprint('dashboard', __name__)


def short_name(full_name):
    """«Ахметова Айгерим Болатовна» -> «Ахметова А. Б.»"""
    parts = full_name.split()
    return ' '.join(parts[:1] + [p[0] + '.' for p in parts[1:3]])


@bp.route('/dashboard')
@role_required(ADMIN, HR)
def show():
    counts = employee_service.status_counts()
    board = {s: [] for s in (EmployeeStatus.ACTIVE, EmployeeStatus.ON_SHIFT, EmployeeStatus.ABSENT)}
    for e in employee_repository.find_all():
        if e['status_id'] in board:
            board[e['status_id']].append({
                'id': e['id'],
                'name': short_name(e['full_name']),
                'initials': ''.join(p[0] for p in e['full_name'].split()[:2]),
                'position': e['position'],
                'department': e['department_name'],
            })
    return render_template('dashboard.html', title='Главная', counts=counts, board=board, today=today(),
                           alerts=notification_service.get_alerts())
