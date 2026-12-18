"""Константы системы: роли, статусы, справочные значения, пороги."""

ADMIN, HR, STAFF = 'admin', 'hr', 'staff'
ROLES = (ADMIN, HR, STAFF)

ROLE_NAMES = {ADMIN: 'Администратор', HR: 'Кадровик', STAFF: 'Медработник'}


class EmployeeStatus:
    """Идентификаторы совпадают с записями справочника employee_statuses."""
    ACTIVE = 1
    ON_SHIFT = 2
    ABSENT = 3
    DISMISSED = 4


EMPLOYEE_STATUS_NAMES = {1: 'Работает', 2: 'На смене', 3: 'Отсутствует', 4: 'Уволен'}

# Цвет значка статуса (классы Bootstrap)
EMPLOYEE_STATUS_BADGES = {1: 'text-bg-success', 2: 'text-bg-primary', 3: 'text-bg-warning', 4: 'text-bg-dark'}

SHIFT_TYPES = {'day': 'Дневная (08:00–20:00)', 'night': 'Ночная (20:00–08:00)', 'duty': 'Суточное дежурство'}
SHIFT_TYPE_SHORT = {'day': 'Дневная', 'night': 'Ночная', 'duty': 'Суточное дежурство'}

SHIFT_STATUS_NAMES = {'open': 'Открыта', 'closed': 'Закрыта', 'cancelled': 'Отменена'}
SHIFT_STATUS_BADGES = {'open': 'text-bg-primary', 'closed': 'text-bg-secondary', 'cancelled': 'text-bg-light border'}

ABSENCE_TYPES = {'vacation': 'Отпуск', 'sick': 'Больничный', 'other': 'Иное'}

TRAINING_TYPES = ['Повышение квалификации', 'Аттестация на категорию', 'Сертификационный курс', 'Семинар']

# За сколько дней до окончания срока выводится предупреждение
EXPIRY_WARNING_DAYS = 30

# Период отчета по умолчанию, дней
REPORT_DEFAULT_DAYS = 90
