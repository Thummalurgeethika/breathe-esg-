# Data model overview

This model is optimized for the assignment’s core requirement: *auditability*.
Every derived value can be traced back to a specific upload event and a specific source row,
and every human action on a record produces an immutable audit trail.

## Tenancy

- `Company`: tenant boundary (all records and logs partitioned by company)
- `CompanyMembership`: links a Django `User` to a `Company` with a role (`ADMIN`, `ANALYST`, `VIEWER`)

## Ingestion lineage

- `DataSource`: one upload event, stores file name, uploader, timestamp, and summary counts
- `EmissionRecord`: canonical record for analyst review
  - `raw_row` preserves the original CSV row (lineage / traceability)
  - `source_row_index` points back to CSV row number within the upload

## Review + audit

- `AnalystReview`: decision artifacts for approve/reject actions
- `AuditLog`: immutable append-only history of actions and field-level edits

## Core emissions fields

`EmissionRecord` stores both original units and normalized fields:

- `quantity`, `unit`: original activity data
- `normalized_quantity`, `normalized_unit`: normalized activity units (e.g., liters, kWh, km)
- `emission_factor`, `total_emission`: factor and result in `kgCO2e`

## Entities (clear “tables and relationships” view)

| Entity | Why it exists | Key fields | Relationships / constraints |
|---|---|---|---|
| `Company` | Tenant boundary for all data and permissions | `id`, `name`, `slug`, `created_at` | One-to-many to everything else |
| `CompanyMembership` | Simple RBAC within a tenant | `user`, `company`, `role` | Unique `(company, user)` prevents duplicate memberships |
| `DataSource` | One upload event (the unit of lineage) | `source_type`, `filename`, `uploaded_by`, counts | One-to-many `DataSource -> EmissionRecord` |
| `EmissionRecord` | Canonical, reviewable row | `raw_row`, `source_row_index`, normalized emissions fields, `status`, `locked` | Unique `(data_source, source_row_index)` supports traceability back to a single row |
| `AnalystReview` | Decision artifact (approve/reject + comment) | `decision`, `reviewed_by`, `reviewed_at` | Many reviews per record (supports re-review patterns) |
| `AuditLog` | Immutable append-only history for creation/edits/decisions | `action`, `field`, `old_value`, `new_value`, `changed_by`, `changed_at` | Partitioned by `company` + linked to `record` |

## Audit-grade design choices (defense)

- **Lineage is first-class**: `DataSource` + `(data_source, source_row_index)` means every record points to an exact upload row.
- **Raw evidence retained**: `raw_row` stores the original parsed row so reviewers can compare canonical fields vs source.
- **Immutability after approval**: `locked=true` prevents “silent edits” to approved numbers; changes require explicit workflow.
- **Queryable by tenant + status/scope/source**: indexes support dashboard queries without scanning all records.
