---
description: Agent 5 (Dispatcher) — Queue emails via Gmail OAuth/MCP and fill portal forms via browser automation with individual approval gates.
---
# Dispatcher Workflow

## Inputs
- `data/queue.json` (from Scribe)
- `data/profile.json`
- `.env`

## Strict Safety & Approval Rules
- **Ask before connecting:** Before initiating Gmail OAuth consent, Chrome/browser automation, LinkedIn, or any portal login, **STOP and ask the user** for confirmation.
- **OAuth-only email:** Send email ONLY through the official **Gmail MCP/OAuth connector** (official Gmail API). Never use SMTP passwords or scripted SMTP workarounds.
- **Individual approval per item:** Never batch-approve. Require explicit user approval individually for **every** email and **every** portal submission.
- **No missing-field guessing:** If a portal form asks for a field not in `data/master-cv.md` or `data/profile.json` (e.g., email, LinkedIn URL, iqama/visa status, notice period, salary expectation), **STOP and ask the user**.

## Steps
1. **Preflight Check:**
   Run `python scripts/dispatcher_helper.py preflight --queue data/queue.json --profile data/profile.json` to verify pending items and check whether `email` / `linkedin_url` / `master_cv_pdf` are populated.
   - If any required profile field or Gmail OAuth connection is missing/expired, **STOP and ask the user**.
2. **Process Each Item Individually:**
   Iterate through items in `data/queue.json` where `status == "pending_approval"`:
   - **If `channel == "direct_email"`:**
     1. Display `To`, `Subject`, `Body`, and `Attachments` (`tailored_cv`, `cover_letter`, or `master_cv.pdf`).
     2. **WAIT for explicit user approval** ("Approve send for `<company>`?").
     3. Only after approval, send via the Gmail MCP/OAuth connector.
     4. Run `python scripts/dispatcher_helper.py mark-done --queue data/queue.json --log data/dispatch_log.json --id <role_id> --status sent`.
   - **If `channel == "portal_only"`:**
     1. Confirm with the user before opening Chrome/browser automation for `<link>`.
     2. Use browser automation to fill the application form field by field from `data/profile.json` and `data/tailored/<role_id>/`.
     3. **PAUSE before clicking Submit** and show the user the completed form (screenshot/field summary).
     4. **WAIT for explicit user approval** ("Approve submit for `<company>`?").
     5. Only after approval, click Submit and run `python scripts/dispatcher_helper.py mark-done --queue data/queue.json --log data/dispatch_log.json --id <role_id> --status submitted`.
