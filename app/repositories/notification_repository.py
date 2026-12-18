"""SQL-запросы для уведомлений о сроках."""
from ..db import query_all


def employees_with_expiring_documents(limit):
    """Работники (кроме уволенных), у которых какой-либо срок наступает не позднее limit."""
    return query_all(
        """SELECT id, full_name, certificate_expiry, medical_exam_expiry, category_expiry
             FROM employees
            WHERE status_id <> 4
              AND (certificate_expiry <= :limit OR medical_exam_expiry <= :limit
                   OR (category_expiry IS NOT NULL AND category_expiry <= :limit))""", {'limit': limit})


def employees_with_training_due(limit):
    """Работники, у которых срок следующего обучения в последней записи не позднее limit."""
    return query_all(
        """SELECT e.id, e.full_name, t.next_due_date
             FROM employees e
             JOIN trainings t ON t.employee_id = e.id
            WHERE e.status_id <> 4
              AND t.id = (SELECT t2.id FROM trainings t2 WHERE t2.employee_id = e.id
                           ORDER BY t2.course_date DESC, t2.id DESC LIMIT 1)
              AND t.next_due_date IS NOT NULL AND t.next_due_date <= :limit""", {'limit': limit})
