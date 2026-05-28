# Tradeoffs / known gaps

- Emission factors are intentionally simplified and hardcoded for demo realism; production would source factors from a governed registry and version them.
- Great Expectations is used in-memory for lightweight checks; a production design would persist suites/checkpoints and provide richer reporting.
- Record edits do not automatically recompute emissions in this scaffold; production would re-run normalization + re-validation on edit.
- Auth is DRF Token for simplicity; production would likely use SSO/OIDC and scoped permissions per company.

