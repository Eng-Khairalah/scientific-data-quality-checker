# SDQC — Repository Instructions

## Read before editing

- `docs/SRS.md` is the authoritative English requirements baseline. Preserve all FR, BR, and NFR identifiers and acceptance criteria.
- `docs/MASTER_PROMPT.md` defines architecture, implementation milestones, engineering constraints, and handoff format.
- If present, read `docs/IMPLEMENTATION_STATUS.md`, `docs/DECISIONS.md`, `docs/TRACEABILITY.md`, and the current working-tree diff before continuing.

## Rules for every agent

- Work only on the milestone explicitly requested by the owner. For a fresh repository, start with M0. Do not automatically advance to the next milestone.
- Use Python/Pandas/Streamlit/Plotly/Pytest. Keep core logic independent of the UI. No AI, database, remote API, login, automatic correction, or table editing.
- Accept arbitrary valid CSV schemas; infer and expose types and criteria, allow overrides, and never infer authoritative scientific truths or mandatory columns without evidence.
- Preserve original bytes and logical cell values, order and row counts. Never silently drop, fix, or impute data. Keep numeric calculations separate from raw data.
- Show correction recommendations in a separate section. Numeric estimates are opt-in, labeled estimates, and never applied or included in statistics or annotated CSV. If evidence is insufficient, abstain from suggesting a value.
- Use a canonical result model, invalidate stale results, and keep all processing local. Protect private uploads; do not publish or push without authorization.
- Run relevant tests and record actual evidence. Update milestone status and requirement traceability. Disclose failures, assumptions, and environment limitations. Never fabricate results.
- Preserve existing user changes. Do not run destructive commands or change global system settings. Do not modify the SRS silently; document and obtain approval for substantive changes.
- Write code, UI, and repository documentation in English; provide milestone explanations and handoffs to the owner in Arabic.

For full instructions and exit gates, read `docs/MASTER_PROMPT.md` rather than relying on this summary alone.
