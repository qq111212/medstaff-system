"""Аутентификация и смена пароля."""
from werkzeug.security import check_password_hash, generate_password_hash

from ..repositories import user_repository
from ..utils.errors import AppError

# Фиктивный хэш: проверка выполняется даже если логин не найден,
# чтобы по времени ответа нельзя было определить существование логина.
DUMMY_HASH = generate_password_hash('dummy-password')


def authenticate(login, password):
    """Возвращает пользователя при успехе или None."""
    user = user_repository.find_active_by_login(login)
    password_hash = user['password_hash'] if user else DUMMY_HASH
    password_ok = check_password_hash(password_hash, str(password or ''))
    return user if user and password_ok else None


def hash_password(password):
    return generate_password_hash(str(password))


def change_password(user_id, current_password, new_password):
    """Смена собственного пароля в профиле."""
    user = user_repository.find_by_id(user_id)
    if not user or not check_password_hash(user['password_hash'], str(current_password or '')):
        raise AppError('Текущий пароль указан неверно')
    user_repository.set_password(user_id, hash_password(new_password))
