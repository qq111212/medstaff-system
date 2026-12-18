"""Точка входа: проверка базы данных и запуск веб-сервера."""
import os
import threading
import webbrowser

from app import create_app
from app.config import Config
from app.db import connect
from db.init_db import initialize, is_initialized


def ensure_database():
    conn = connect(Config.DB_PATH)
    if not is_initialized(conn):
        print('База данных не найдена — создаю ее с демонстрационными данными...')
        initialize(conn)
        print('Готово. Учетные записи: admin / Admin123!, hr / Hr123456!, medic1 / Medic123!')
    conn.close()


app = create_app()

if __name__ == '__main__':
    ensure_database()
    print(f'Система учета медицинских работников запущена: http://localhost:{Config.PORT}')
    print('Для остановки нажмите Ctrl+C или закройте это окно')
    if not os.getenv('NO_BROWSER'):
        threading.Timer(1.5, webbrowser.open, (f'http://localhost:{Config.PORT}',)).start()
    app.run(host='127.0.0.1', port=Config.PORT, debug=False)
