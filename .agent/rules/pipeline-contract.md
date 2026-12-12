---
trigger: always_on
---
# Pipeline Contract & Stop Conditions

## Sequential Pipeline Order
1. **Scout** -> writes `data/roles.json` (10-25 deduplicated roles)
2. **Analyst** -> reads `data/roles.json`, writes `data/analyzed_roles.json`
3. **Tailor** -> reads `data/analyzed_roles.json` + master CV, writes `data/tailored/<role_slug>/`
4. **Scribe** -> reads `data/analyzed_roles.json` + `data/tailored/<role_slug>/`, writes `data/drafts/<role_slug>.md` and `data/queue.json`
5. **Dispatcher** -> reads `data/queue.json`, dispatches individually after per-item user approval, logs to `data/dispatch_log.json`

## Deduplication Key
Roles must be deduplicated by normalized `(company, title)` and canonical `link` URL (stripping tracking query parameters).

## Credentials & Environment
- Never write API keys, OAuth tokens, or passwords into code, workflows, or data files.
- Read all configuration and secrets from `.env` (see `.env.example`).

## Mandatory Stop Conditions
Pause immediately and request user review whenever:
1. A connection, login, or API key is needed (including an expired or missing OAuth token).
2. An agent is about to send an email or submit a portal application.
3. A portal form requires information not present in `data/master-cv.md` or `data/profile.json`.
4. A role's contact path is unclear (`unclear` channel).
5. The master CV file is absent or unreadable.
6. Any agent fails twice on the same step.
