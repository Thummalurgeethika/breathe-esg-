# Sources, formats, and assumptions

This repo focuses on the *ingestion + auditability* problem (turning messy exports into reviewable, traceable records).
It intentionally uses simplified emission-factor logic and typical magnitudes, and does not claim regulatory accuracy.

In a real production program you would:
- Use audited factor libraries/registries with explicit versioning (jurisdiction + year + methodology).
- Store factor provenance alongside every computed emission.
- Add a full units library (and explicit conversions) rather than ad-hoc conversions per source.

## Formats researched (why the sample CSVs look like this)

The sample files in `samples/` are shaped to resemble common “export to CSV” patterns from enterprise systems.
The exact column names vary by company configuration and locale; the goal here is to mimic the kinds of problems
that appear in the wild: inconsistent headers, mixed units, missing identifiers, and human-entered text fields.

### 1) SAP procurement / fuel / materials exports (Scope 1 / Scope 3 upstream)

Typical SAP exports used for ESG activity tracking come from procurement and goods movement reporting
(e.g., purchase orders, material documents, service entry sheets). Common characteristics:
- Multiple identifiers that are sometimes missing: vendor, plant/site, cost center, material group.
- Quantity + unit of measure where units are SAP-specific or abbreviated (EA, L, GAL, KG, etc.).
- Dates that may be document date vs posting date (affects monthly rollups).
- “Description” fields that are free-text and messy.

How this influenced `samples/sap_fuel_procurement_export.csv`:
- Includes a vendor-like field + a facility/site code surrogate.
- Has quantity + unit with some unit variance and whitespace issues.
- Has rows that are incomplete to exercise validation and rejection paths.

### 2) Utility portal exports (Scope 2 electricity; sometimes gas/water)

Utility providers and energy portals commonly export “billing period” tables:
- Billing periods that do not align to calendar months.
- Meter identifiers (meter number / service point) that are often the only stable join key.
- Usage values in kWh, MWh, or occasionally “estimated” values.
- Separate demand charges, taxes, and line items that are not directly relevant for emissions.

How this influenced `samples/utility_electricity_portal_export.csv`:
- Represents a bill/usage table with period dates and a kWh-like quantity.
- Includes occasional missing or malformed fields to trigger dataset checks.
- Uses an external-looking account/meter-ish identifier to mimic real joins.

### 3) Corporate travel exports (Scope 3: business travel)

Travel and expense tools (e.g., Concur/Navan) export trips/segments with:
- Trip-level vs segment-level rows (air, rail, hotel, car) with different units and fields.
- Distance sometimes missing (especially if only the expense line is exported).
- Currency conversions and taxes embedded in totals.
- Traveler identity fields that may be PII and need redaction.

How this influenced `samples/corporate_travel_export.csv`:
- Uses segment-like rows (mode, route, distance/units) and mixed completeness.
- Includes fields that look like traveler/department proxies (but avoids real PII).

## Why sample data is “messy on purpose”

Review workflows fail when the pipeline only works on perfect files. The samples include:
- Header and whitespace inconsistencies
- Missing values and type coercion issues
- Mixed units that require normalization
- A few “suspicious” magnitudes to exercise anomaly flags

This ensures the app demonstrates the key deliverable: a controlled ingestion path that produces
reviewable `EmissionRecord`s with retained lineage (`raw_row`) and an immutable `AuditLog` trail.

## What breaks in real deployment (beyond the assignment scope)

Even with the same nominal “source type”, production ingestion breaks on:
- File encodings (UTF-8 vs Windows-1252), delimiter variance, and embedded commas/quotes.
- Locale differences (decimal separators, date formats, currency symbols).
- Header drift across vendors/regions (“kWh” vs “Usage (kWh)” vs “Consumption”).
- Multi-sheet Excel exports (CSV is a simplification).
- Identity / mapping problems (meter IDs, facility master data, vendor normalization).
- Duplicate loads and partial reruns (idempotency + reconciliation are required).
- Emission factor governance (year/region/method changes and retroactive restatement).

Those issues are why the platform design here keeps:
- Upload lineage (`DataSource`, `raw_row`, `source_row_index`) for traceability.
- A validation pipeline that can fail fast or mark rows as suspicious for analyst review.
