"""Подключение маршрутов всех модулей."""
from flask import g, redirect

from ..menu import home_for


def register_blueprints(app):
    from . import (absences, auth, cabinet, dashboard, departments, employees, profile, reports, shifts,
                   trainings, users)
    for module in (auth, dashboard, cabinet, employees, departments, shifts, trainings, absences, reports,
                   users, profile):
        app.register_blueprint(module.bp)

    @app.route('/')
    def index():
        return redirect(home_for(g.user['role']) if g.user else '/login')
