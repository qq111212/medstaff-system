"""Уведомления о просроченных и истекающих сроках."""
from ..constants import EXPIRY_WARNING_DAYS
from ..repositories import notification_repository as repository
from ..utils.dates import add_days, days_between, today


def get_alerts():
    now = today()
    limit = add_days(now, EXPIRY_WARNING_DAYS)
    items = []

    def add(category, subject, date, link):
        days_left = days_between(now, date)
        items.append({'category': category, 'subject': subject, 'date': date,
                      'days_left': days_left, 'expired': days_left < 0,
                      'link': link})

    for e in repository.employees_with_expiring_documents(limit):
        name, link = e['full_name'], f'/employees/{e["id"]}'
        if e['certificate_expiry'] <= limit:
            add('Сертификат специалиста', name, e['certificate_expiry'], link)
        if e['medical_exam_expiry'] <= limit:
            add('Медосмотр', name, e['medical_exam_expiry'], link)
        if e['category_expiry'] and e['category_expiry'] <= limit:
            add('Квалификационная категория', name, e['category_expiry'], link)

    for e in repository.employees_with_training_due(limit):
        link = f'/employees/{e["id"]}'
        add('Следующее обучение', e['full_name'], e['next_due_date'], link)

    return sorted(items, key=lambda item: item['date'])
