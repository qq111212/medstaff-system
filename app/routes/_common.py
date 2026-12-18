"""Общие функции маршрутов."""
from flask import flash, redirect

from ..utils.errors import AppError


def attempt(action, on_user_error):
    """Выполняет действие; ошибку бизнес-правила (400) передает в on_user_error, остальные — дальше."""
    try:
        return action()
    except AppError as err:
        if err.status == 400:
            return on_user_error(err)
        raise


def flash_redirect(err, url):
    flash(err.message, 'danger')
    return redirect(url)


def form_dict(form):
    return {k: form.get(k) for k in form.keys()}
