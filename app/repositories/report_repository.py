"""SQL-запросы для отчетов."""
from ..constants import EmployeeStatus
from ..db import query_all


def summary_by_department(date_from, date_to):
    """Сводка по каждому отделению за период (даты включительно)."""
    sql = """
    SELECT d.id, d.name,
      (SELECT COUNT(*) FROM employees e
        WHERE e.department_id = d.id AND e.hire_date <= :date_to
          AND e.status_id <> :dismissed) AS staff_count,
      (SELECT COUNT(*) FROM shifts s
        WHERE s.department_id = d.id AND s.status = 'closed'
          AND substr(s.start_time, 1, 10) BETWEEN :date_from AND :date_to
      ) AS shifts_count,
      (SELECT COALESCE(SUM(s.hours), 0) FROM shifts s
        WHERE s.department_id = d.id AND s.status = 'closed'
          AND substr(s.start_time, 1, 10) BETWEEN :date_from AND :date_to
      ) AS hours,
      (SELECT COALESCE(SUM(julianday(MIN(a.date_to, :date_to))
                         - julianday(MAX(a.date_from, :date_from)) + 1), 0)
         FROM absences a JOIN employees e ON e.id = a.employee_id
        WHERE e.department_id = d.id
          AND a.date_from <= :date_to AND a.date_to >= :date_from
      ) AS absence_days,
      (SELECT COALESCE(SUM(t.cost), 0)
         FROM trainings t JOIN employees e ON e.id = t.employee_id
        WHERE e.department_id = d.id
          AND t.course_date BETWEEN :date_from AND :date_to
      ) AS training_cost
    FROM departments d
    ORDER BY d.name"""
    return query_all(sql, {
        'date_from': date_from,
        'date_to': date_to,
        'dismissed': EmployeeStatus.DISMISSED,
    })
