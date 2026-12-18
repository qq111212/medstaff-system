"""Создание и настройка приложения Flask."""
import logging

from flask import Flask, flash, g, redirect, render_template, request

from . import constants
from .config import Config
from .db import close_db
from .menu import home_for, menu_for
from .security import csrf_protect, load_current_user
from .utils import dates, helpers
from .utils.errors import AppError


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)

    app.teardown_appcontext(close_db)
    app.before_request(load_current_user)
    app.before_request(csrf_protect)

    @app.after_request
    def security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        return response

    # Функции и константы, доступные во всех шаблонах
    @app.context_processor
    def template_globals():
        from flask import session
        user = g.get('user')
        return {
            'current_user': user,
            'menu': menu_for(user['role'], request.path) if user else [],
            'csrf_token': session.get('csrf_token', ''),
            'C': constants,
            'today': dates.today,
            'add_days': dates.add_days,
            'days_between': dates.days_between,
            'to_input_dt': dates.to_input_datetime,
        }

    app.jinja_env.filters.update(
        fdate=dates.format_date,
        fdt=dates.format_datetime,
        fhours=helpers.format_hours,
        fmoney=helpers.format_money,
    )

    from .routes import register_blueprints
    register_blueprints(app)

    @app.errorhandler(AppError)
    def handle_app_error(err):
        if err.status == 403:
            return render_template('errors/403.html', title='Доступ запрещен'), 403
        if err.status == 404:
            return render_template('errors/404.html', title='Страница не найдена'), 404
        # Нарушение бизнес-правила, не обработанное в маршруте: сообщение и возврат назад
        flash(err.message, 'danger')
        user = g.get('user')
        return redirect(request.referrer or (home_for(user['role']) if user else '/login'))

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template('errors/403.html', title='Доступ запрещен'), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template('errors/404.html', title='Страница не найдена'), 404

    @app.errorhandler(405)
    def not_allowed(_e):
        return render_template('errors/404.html', title='Страница не найдена'), 405

    @app.errorhandler(500)
    def server_error(_e):
        logging.exception('Внутренняя ошибка сервера')
        return render_template('errors/500.html', title='Ошибка сервера'), 500

    return app
