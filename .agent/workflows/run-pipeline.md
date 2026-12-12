---
description: End-to-end sequential job application pipeline (Scout -> Analyst -> Tailor -> Scribe -> Dispatcher).
---
# Run Pipeline Workflow

Execute the five agents in strict sequential order, respecting all `.agent/rules/` stop conditions and approval gates:

1. **Scout** (`.agent/workflows/scout.md`) -> produces `data/roles.json` (10–25 deduplicated roles).
2. **Analyst** (`.agent/workflows/analyst.md`) -> produces `data/analyzed_roles.json` (fit scores + `direct_email` / `portal_only` classification).
3. **Tailor** (`.agent/workflows/tailor.md`) -> produces `data/tailored/<role_id>/tailored_cv.md` and `cover_letter.md`.
4. **Scribe** (`.agent/workflows/scribe.md`) -> produces `data/drafts/<role_id>.md` and `data/queue.json`.
5. **Dispatcher** (`.agent/workflows/dispatcher.md`) -> asks before connecting Gmail OAuth / Chrome, then pauses for **individual user approval** before every email send and every portal submission.
