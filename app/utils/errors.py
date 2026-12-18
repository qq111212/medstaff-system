"""Ошибка бизнес-правила: текст показывается пользователю как есть."""


class AppError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status
