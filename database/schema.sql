-- PostgreSQL reference schema (Django creates these tables automatically with `migrate`).
-- Shown here so students can see the structure. Every business table has tenant_id.
-- Run only if you prefer raw SQL instead of Django migrations.

DROP TABLE IF EXISTS core_salary;
DROP TABLE IF EXISTS core_leave;
DROP TABLE IF EXISTS core_attendance;
DROP TABLE IF EXISTS core_employee;
DROP TABLE IF EXISTS core_department;
DROP TABLE IF EXISTS accounts_payment;
DROP TABLE IF EXISTS accounts_subscription;
DROP TABLE IF EXISTS accounts_plan;
DROP TABLE IF EXISTS website_contactmessage;
DROP TABLE IF EXISTS accounts_user;
DROP TABLE IF EXISTS accounts_tenant;

CREATE TABLE accounts_tenant (
  id           BIGSERIAL PRIMARY KEY,
  name         VARCHAR(150) NOT NULL,
  is_active    BOOLEAN NOT NULL DEFAULT TRUE,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE accounts_user (
  id           BIGSERIAL PRIMARY KEY,
  username     VARCHAR(150) NOT NULL UNIQUE,
  password     VARCHAR(128) NOT NULL,
  email        VARCHAR(254) NOT NULL DEFAULT '',
  first_name   VARCHAR(150) NOT NULL DEFAULT '',
  role         VARCHAR(20) NOT NULL DEFAULT 'employee',
  tenant_id    BIGINT REFERENCES accounts_tenant(id) ON DELETE CASCADE
);
CREATE INDEX accounts_user_tenant_idx ON accounts_user(tenant_id);

CREATE TABLE accounts_plan (
  id            BIGSERIAL PRIMARY KEY,
  name          VARCHAR(60) NOT NULL UNIQUE,
  price_pkr     NUMERIC(10,2) NOT NULL,
  duration_days INTEGER NOT NULL DEFAULT 30,
  is_active     BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE accounts_subscription (
  id          BIGSERIAL PRIMARY KEY,
  tenant_id   BIGINT NOT NULL REFERENCES accounts_tenant(id) ON DELETE CASCADE,
  plan_id     BIGINT NOT NULL REFERENCES accounts_plan(id),
  status      VARCHAR(20) NOT NULL DEFAULT 'pending',
  start_date  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  end_date    TIMESTAMPTZ NOT NULL
);
CREATE INDEX accounts_subscription_tenant_idx ON accounts_subscription(tenant_id);

CREATE TABLE accounts_payment (
  id              BIGSERIAL PRIMARY KEY,
  tenant_id       BIGINT NOT NULL REFERENCES accounts_tenant(id) ON DELETE CASCADE,
  subscription_id BIGINT NOT NULL REFERENCES accounts_subscription(id) ON DELETE CASCADE,
  amount_pkr      NUMERIC(10,2) NOT NULL,
  method          VARCHAR(20) NOT NULL,
  reference       VARCHAR(100) NOT NULL DEFAULT '',
  status          VARCHAR(20) NOT NULL DEFAULT 'pending',
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX accounts_payment_tenant_idx ON accounts_payment(tenant_id);

CREATE TABLE website_contactmessage (
  id          BIGSERIAL PRIMARY KEY,
  name        VARCHAR(120) NOT NULL,
  email       VARCHAR(254) NOT NULL,
  phone       VARCHAR(40) NOT NULL DEFAULT '',
  message     TEXT NOT NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE core_department (
  id          BIGSERIAL PRIMARY KEY,
  tenant_id   BIGINT NOT NULL REFERENCES accounts_tenant(id) ON DELETE CASCADE,
  name        VARCHAR(120) NOT NULL,
  manager_id  BIGINT REFERENCES accounts_user(id) ON DELETE SET NULL,
  UNIQUE (tenant_id, name)
);

CREATE TABLE core_employee (
  id           BIGSERIAL PRIMARY KEY,
  tenant_id    BIGINT NOT NULL REFERENCES accounts_tenant(id) ON DELETE CASCADE,
  user_id      BIGINT UNIQUE REFERENCES accounts_user(id) ON DELETE SET NULL,
  code         VARCHAR(30) NOT NULL,
  full_name    VARCHAR(150) NOT NULL,
  email        VARCHAR(254) NOT NULL DEFAULT '',
  phone        VARCHAR(40) NOT NULL DEFAULT '',
  designation  VARCHAR(120) NOT NULL DEFAULT '',
  department_id BIGINT REFERENCES core_department(id) ON DELETE SET NULL,
  daily_rate   NUMERIC(10,2) NOT NULL DEFAULT 0,
  joined_on    DATE,
  is_active    BOOLEAN NOT NULL DEFAULT TRUE,
  UNIQUE (tenant_id, code)
);
CREATE INDEX core_employee_tenant_idx ON core_employee(tenant_id);

CREATE TABLE core_attendance (
  id          BIGSERIAL PRIMARY KEY,
  tenant_id   BIGINT NOT NULL REFERENCES accounts_tenant(id) ON DELETE CASCADE,
  employee_id BIGINT NOT NULL REFERENCES core_employee(id) ON DELETE CASCADE,
  date        DATE NOT NULL,
  status      VARCHAR(10) NOT NULL DEFAULT 'present',
  UNIQUE (tenant_id, employee_id, date)
);

CREATE TABLE core_leave (
  id          BIGSERIAL PRIMARY KEY,
  tenant_id   BIGINT NOT NULL REFERENCES accounts_tenant(id) ON DELETE CASCADE,
  employee_id BIGINT NOT NULL REFERENCES core_employee(id) ON DELETE CASCADE,
  start_date  DATE NOT NULL,
  end_date    DATE NOT NULL,
  reason      VARCHAR(255) NOT NULL DEFAULT '',
  status      VARCHAR(10) NOT NULL DEFAULT 'pending',
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE core_salary (
  id           BIGSERIAL PRIMARY KEY,
  tenant_id    BIGINT NOT NULL REFERENCES accounts_tenant(id) ON DELETE CASCADE,
  employee_id  BIGINT NOT NULL REFERENCES core_employee(id) ON DELETE CASCADE,
  month        VARCHAR(7) NOT NULL,
  days_worked  NUMERIC(5,2) NOT NULL DEFAULT 0,
  daily_rate   NUMERIC(10,2) NOT NULL DEFAULT 0,
  deductions   NUMERIC(10,2) NOT NULL DEFAULT 0,
  net_pay      NUMERIC(12,2) NOT NULL DEFAULT 0,
  UNIQUE (tenant_id, employee_id, month)
);