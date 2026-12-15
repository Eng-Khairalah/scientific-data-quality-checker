# Start here — SDQC

This package contains the English SRS and the engineering instructions for Codex and Antigravity. It is a requirements and agent-instruction starter, not an implemented application. M0–M8 have not yet been executed.

## Files

- `docs/SRS.md`: authoritative requirements, translated from the Arabic SRS v1.0.
- `docs/MASTER_PROMPT.md`: full implementation brief and milestone gates.
- `AGENTS.md`: persistent repository instructions for coding agents. Explicitly ask any agent that does not automatically load this file to read it.

## First run

Extract this package into an empty project folder (or copy these documents into your existing repository after reviewing conflicts). Open that folder in one coding agent, then send:

> Read AGENTS.md, docs/SRS.md, and docs/MASTER_PROMPT.md completely. Follow the master prompt and execute M0 only. Inspect the workspace, create the decisions, traceability, and implementation status documents, then provide the actual M0 handoff in Arabic. Do not start M1 or implement the application yet.

## Continuing

After reviewing M0, instruct the agent to execute M1 only. Repeat for M2–M8 after reviewing each preceding gate. To switch agents, close the previous editing session and ask the new agent to inspect the current code, Git diff, decisions, status, and traceability before continuing the requested milestone.

No packages, application modules, remote repository, or test results are included in this starter. The coding agent creates them during the appropriate milestones.
