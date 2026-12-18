# SDQC — Repository Instructions

## Standing Git policy for all agents

The [SDQC repository](https://github.com/Eng-Khairalah/scientific-data-quality-checker) is public. Verify the repository and destination before publishing. The owner authorized incremental pushes of reviewed M8.1 work and the Windows verification workflow to `origin/main`. Publish v0.8.1 only after the full suite and browser verification pass on the release commit. License selection is deferred. Do not change visibility or assume permission for other milestones, repositories or releases.

1. After each coherent, independent change review the working-tree diff and untracked files. Run the relevant automated tests. Check for unintended content, secrets, sensitive paths, private or uploaded data and generated artifacts.
2. Stage only this change and its associated tests where practical. Review the staged diff, names and whitespace before committing. Never include secrets or private artifacts.
3. Make a focused English Conventional Commit using `feat`, `fix`, `test`, `docs`, `refactor`, `chore`, `perf` or `style`. Avoid broken intermediate commits, trivial churn and unrelated batches.
4. Immediately push each approved commit to the confirmed public origin. Verify the published commit SHA and its tree before continuing. Do not defer publication to milestone end. Record local commits and verified publication separately.
5. On failure keep the local commit, report the actual failure, resolve authorized connectivity or authentication issues and reconcile remote work safely before resuming publication. Never force-push or rewrite remote history. Never change global Git settings, install watchers or run background commit services.

Stop at the requested milestone for owner review. Keep one active editor. This policy applies equally to Codex, Antigravity and future agents.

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
