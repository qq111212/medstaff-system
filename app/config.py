"""Настройки приложения из файла .env (или переменных окружения)."""
import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


def _db_path():
    value = os.getenv('DB_PATH', 'data/medstaff.db')
    path = Path(value)
    return str(path if path.is_absolute() else BASE_DIR / path)


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'medstaff-dev-secret-change-me')
    DB_PATH = _db_path()
    PORT = int(os.getenv('PORT', '5000'))
    SESSION_COOKIE_NAME = 'medstaff_session'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = False  # при публикации по HTTPS установить True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    MAX_CONTENT_LENGTH = 100 * 1024
