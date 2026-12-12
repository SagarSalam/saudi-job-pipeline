---
description: Agent 4 (Scribe) — Draft short, human-sounding outreach emails and build the dispatch queue.
---
# Scribe Workflow

## Inputs
- `data/analyzed_roles.json`
- `data/tailored/<role_id>/`
- `data/profile.json`

## Style Rules (Strict)
- Short, direct, human-sounding outreach (3–5 sentences).
- **No templates**, **no buzzwords** (`synergy`, `rockstar`, `passionate`, `leverage`, `guru`, `ninja`, `dynamic`), and **zero exclamation marks (`!`)**.
- Only reference real projects and experience from `data/master-cv.md`.

## Steps
1. **Draft Outreach per Role:**
   For each role in `data/analyzed_roles.json`:
   - Write `data/drafts/<role_id>.md` containing `Subject:` and email body (for `direct_email` roles) or a short intro note (for `portal_only` roles that include an optional message box).
2. **Lint Drafts & Build Queue:**
   Run `python scripts/scribe_helper.py build-queue --analyzed data/analyzed_roles.json --drafts-dir data/drafts --tailored-dir data/tailored --output data/queue.json` to:
   - Lint every draft for banned buzzwords, template greetings, and exclamation marks.
   - Build `data/queue.json` with `status: "pending_approval"` for every item.
3. **Handoff:** Pass `data/queue.json` to **Dispatcher**.
