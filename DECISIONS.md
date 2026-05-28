# Architecture decisions

1. **Tenant isolation via `company_id` on every query**
   - Simple, explicit, and easy to reason about for the assignment.
2. **Upload-lineage preserved in `DataSource` + `raw_row`**
   - Supports auditor traceability to original exports.
3. **Validation pipeline layers**
   - Cerberus for quick required-field checks on raw canonical keys
   - Pydantic for typed coercion + rule validation
   - Great Expectations for dataset-style assertions (missing values, negatives)
4. **Approval locks records**
   - Approved records become immutable (audit-grade behavior).

## Why CSV upload (and not direct source APIs)

CSV upload is the lowest-friction integration surface for an ESG ingestion platform:
- Every enterprise system can export CSV/Excel, even when API access is restricted.
- It matches the reality of ESG data collection: a lot of activity data arrives as files (email, portals, shared drives).
- It keeps the review/audit goal front-and-center: the platform must preserve “what was received” (`raw_row`) and who uploaded it.

In production you would typically support both:
- **Batch file ingestion** (SFTP/object storage drop + scheduled processing)
- **Direct APIs** (Concur/Navan, utility aggregators, ERP connectors) when customers can grant access

## Why not PDF parsing (bills, invoices)

PDF ingestion is common for utilities and invoices, but it’s intentionally out of scope here because:
- PDFs are presentation formats; tables often require OCR/heuristics and are brittle across providers.
- The error surface is huge (layout drift, scanned documents, multi-page totals).
- For auditability you still need the original artifact, an extraction trace, and human review for edge cases.

The platform design here is compatible with PDF ingestion later (store the artifact as a `DataSource` attachment and write a parser),
but the assignment focuses on the downstream guarantees: validation, normalization, review, and audit logging.

## Why not “just parse everything into the canonical schema”

This implementation intentionally preserves ambiguity:
- Raw source rows are stored verbatim (`EmissionRecord.raw_row`) so auditors can see exactly what came in.
- Canonical fields are populated *as best effort* and flagged when suspicious/invalid.

That mirrors real-world ingestion, where the goal is not silent transformation, but controlled transformation with traceability.

## Subsets explicitly ignored (by design)

To keep scope focused, this scaffold does **not** implement:
- Full GHG Protocol coverage (beyond a small set of Scope 1/2/3 patterns)
- A governed emission factor registry (versioned factors by geography/year/methodology)
- Idempotent reprocessing/reconciliation across repeated loads (dedupe keys, restatement workflow)
- Facility/meter master-data management (authoritative mapping tables)
- Data retention policies, legal holds, and evidence management for attachments
- SSO / SCIM, MFA, and fine-grained RBAC beyond `CompanyMembership` roles
