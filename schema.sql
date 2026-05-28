-- PostgreSQL schema (Django-managed in practice).
-- This file is provided for review/reference and is not used by migrations.

CREATE TABLE company (
  id uuid PRIMARY KEY,
  name varchar(255) NOT NULL,
  slug varchar(80) UNIQUE NOT NULL,
  created_at timestamptz NOT NULL
);

CREATE TABLE company_membership (
  id uuid PRIMARY KEY,
  company_id uuid NOT NULL REFERENCES company(id) ON DELETE CASCADE,
  user_id bigint NOT NULL,
  role varchar(20) NOT NULL,
  created_at timestamptz NOT NULL,
  UNIQUE (company_id, user_id)
);

CREATE TABLE data_source (
  id uuid PRIMARY KEY,
  company_id uuid NOT NULL REFERENCES company(id) ON DELETE CASCADE,
  source_type varchar(20) NOT NULL,
  filename varchar(255) NOT NULL,
  uploaded_at timestamptz NOT NULL,
  uploaded_by_id bigint NULL,
  row_count integer NOT NULL DEFAULT 0,
  valid_count integer NOT NULL DEFAULT 0,
  invalid_count integer NOT NULL DEFAULT 0,
  suspicious_count integer NOT NULL DEFAULT 0
);

CREATE TABLE emission_record (
  id uuid PRIMARY KEY,
  company_id uuid NOT NULL REFERENCES company(id) ON DELETE CASCADE,
  data_source_id uuid NOT NULL REFERENCES data_source(id) ON DELETE CASCADE,
  source_row_index integer NOT NULL,
  source_type varchar(20) NOT NULL,
  raw_row jsonb NOT NULL,
  scope varchar(20) NOT NULL,
  activity_type varchar(120) NOT NULL,
  activity_date date NULL,
  facility_code varchar(80) NOT NULL DEFAULT '',
  vendor varchar(255) NOT NULL DEFAULT '',
  currency varchar(16) NOT NULL DEFAULT '',
  quantity numeric(18,6) NULL,
  unit varchar(40) NOT NULL DEFAULT '',
  normalized_quantity numeric(18,6) NULL,
  normalized_unit varchar(16) NOT NULL DEFAULT 'kgCO2e',
  emission_factor numeric(18,10) NULL,
  total_emission numeric(18,6) NULL,
  status varchar(30) NOT NULL,
  locked boolean NOT NULL DEFAULT false,
  is_suspicious boolean NOT NULL DEFAULT false,
  validation_errors jsonb NOT NULL,
  validation_warnings jsonb NOT NULL,
  created_at timestamptz NOT NULL,
  updated_at timestamptz NOT NULL,
  UNIQUE (data_source_id, source_row_index)
);

CREATE TABLE analyst_review (
  id uuid PRIMARY KEY,
  record_id uuid NOT NULL REFERENCES emission_record(id) ON DELETE CASCADE,
  reviewed_by_id bigint NULL,
  decision varchar(20) NOT NULL,
  comment text NOT NULL DEFAULT '',
  reviewed_at timestamptz NOT NULL
);

CREATE TABLE audit_log (
  id uuid PRIMARY KEY,
  company_id uuid NOT NULL REFERENCES company(id) ON DELETE CASCADE,
  record_id uuid NOT NULL REFERENCES emission_record(id) ON DELETE CASCADE,
  action varchar(20) NOT NULL,
  field varchar(120) NOT NULL DEFAULT '',
  old_value jsonb NULL,
  new_value jsonb NULL,
  changed_by_id bigint NULL,
  changed_at timestamptz NOT NULL
);

CREATE INDEX idx_emission_company_status ON emission_record(company_id, status);
CREATE INDEX idx_emission_company_scope ON emission_record(company_id, scope);
CREATE INDEX idx_emission_company_source ON emission_record(company_id, source_type);

