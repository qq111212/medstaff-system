"""Раздел «Отчеты»."""
from flask import Blueprint, render_template, request

from ..constants import ADMIN, HR
from ..security import role_required
from ..services import report_service
from ._common import attempt

bp = Blueprint('reports', __name__)


@bp.route('/reports')
@role_required(ADMIN, HR)
def index():
    query = {'date_from': request.args.get('date_from', ''), 'date_to': request.args.get('date_to', '')}

    def action():
        report = report_service.by_department(query['date_from'], query['date_to'])
        return render_template('reports/index.html', title='Отчет по отделениям', report=report, query=query,
                               error=None)
    return attempt(action, lambda err: (render_template('reports/index.html', title='Отчет по отделениям',
                                                        report=None, query=query, error=err.message), 422))
