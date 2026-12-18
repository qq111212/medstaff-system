-- Система учета медицинских работников: структура базы данных (SQLite)
-- Даты хранятся в формате ГГГГ-ММ-ДД, дата и время — ГГГГ-ММ-ДД ЧЧ:ММ


CREATE TABLE users (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  login         TEXT    NOT NULL UNIQUE,
  password_hash TEXT    NOT NULL,
  full_name     TEXT    NOT NULL,
  role          TEXT    NOT NULL CHECK (role IN ('admin', 'hr', 'staff')),
  is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
  created_at    TEXT    NOT NULL
);

CREATE TABLE departments (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  name      TEXT NOT NULL UNIQUE,
  head_name TEXT,
  phone     TEXT,
  location  TEXT
);

CREATE TABLE employee_statuses (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE employees (
  id                  INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id             INTEGER UNIQUE REFERENCES users (id) ON DELETE SET NULL,
  personnel_number    TEXT    NOT NULL UNIQUE,
  iin                 TEXT    NOT NULL UNIQUE
                      CHECK (length(iin) = 12 AND iin NOT GLOB '*[^0-9]*'),
  full_name           TEXT    NOT NULL,
  position            TEXT    NOT NULL,
  department_id       INTEGER NOT NULL REFERENCES departments (id) ON DELETE RESTRICT,
  phone               TEXT,
  hire_date           TEXT    NOT NULL,
  status_id           INTEGER NOT NULL REFERENCES employee_statuses (id),
  certificate_expiry  TEXT    NOT NULL,
  medical_exam_expiry TEXT    NOT NULL,
  category_expiry     TEXT
);

CREATE TABLE shifts (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  employee_id   INTEGER NOT NULL REFERENCES employees (id) ON DELETE RESTRICT,
  department_id INTEGER NOT NULL REFERENCES departments (id) ON DELETE RESTRICT,
  created_by    INTEGER NOT NULL REFERENCES users (id) ON DELETE RESTRICT,
  start_time    TEXT    NOT NULL,
  end_time      TEXT,
  shift_type    TEXT    NOT NULL
                CHECK (shift_type IN ('day', 'night', 'duty')),
  hours         REAL    CHECK (hours IS NULL OR hours >= 0),
  note          TEXT,
  status        TEXT    NOT NULL DEFAULT 'open'
                CHECK (status IN ('open', 'closed', 'cancelled')),
  CHECK (end_time IS NULL OR end_time >= start_time)
);

-- У работника может быть только одна незакрытая смена
CREATE UNIQUE INDEX ux_shifts_open_employee
  ON shifts (employee_id) WHERE status = 'open';
CREATE INDEX ix_shifts_employee   ON shifts (employee_id);
CREATE INDEX ix_shifts_department ON shifts (department_id);
CREATE INDEX ix_shifts_start      ON shifts (start_time);

CREATE TABLE training_types (
  id   INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE trainings (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  employee_id   INTEGER NOT NULL REFERENCES employees (id) ON DELETE RESTRICT,
  type_id       INTEGER NOT NULL REFERENCES training_types (id),
  course_date   TEXT    NOT NULL,
  hours         INTEGER NOT NULL CHECK (hours > 0),
  cost          REAL    NOT NULL DEFAULT 0 CHECK (cost >= 0),
  provider      TEXT,
  next_due_date TEXT,
  CHECK (next_due_date IS NULL OR next_due_date > course_date)
);
CREATE INDEX ix_trainings_employee ON trainings (employee_id);

CREATE TABLE absences (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  employee_id  INTEGER NOT NULL REFERENCES employees (id) ON DELETE RESTRICT,
  absence_type TEXT    NOT NULL CHECK (absence_type IN ('vacation', 'sick', 'other')),
  date_from    TEXT    NOT NULL,
  date_to      TEXT    NOT NULL,
  document     TEXT,
  CHECK (date_to >= date_from)
);
CREATE INDEX ix_absences_employee ON absences (employee_id);
