---
description: Agent 1 (Scout) — Discover and deduplicate 10–25 Saudi Arabia tech roles from reachable job boards.
---
# Scout Workflow

## Inputs
- `data/profile.json` (role targets and Saudi Arabia locations)
- `.env` (optional `MIN_ROLES_PER_RUN`, `MAX_ROLES_PER_RUN`, `SERPAPI_KEY`, `JSEARCH_RAPIDAPI_KEY`)

## Steps
1. **Load Targets:** Read `role_targets` and `locations` from `data/profile.json`.
2. **Check Source Reachability (No-Login First):**
   Run `python scripts/scout_helper.py check-sources` to test which public/no-login boards are reachable without authentication:
   - Public/no-login candidates: Company career pages (Greenhouse, Lever, Ashby), Indeed Saudi (`sa.indeed.com`), Naukrigulf (`naukrigulf.com`), RemoteOK, WeWorkRemotely.
   - Login-gated candidates: LinkedIn Jobs, Bayt, GulfTalent.
   Report the reachable list to the user. If a login-gated source is needed and not yet connected, **STOP and ask the user** before opening a logged-in browser session.
3. **Collect Roles:**
   Query reachable public sources (and user-approved logged-in sources) for the target roles across Riyadh, Jeddah, and anywhere in Saudi Arabia / Remote Saudi.
   For each role, capture:
   - `id`: deterministic slug (`<company>-<title>-<short_hash>`)
   - `title`: exact job title
   - `company`: company name
   - `location`: city / remote status
   - `link`: canonical job URL (strip tracking params)
   - `posted_date`: ISO date or posted text
   - `source`: board name (e.g., `indeed`, `naukrigulf`, `company_careers`, `linkedin`)
   - `description`: full job description text
4. **Deduplicate & Validate:**
   Write raw candidates to `data/roles.json` and run `python scripts/scout_helper.py validate --input data/roles.json` to deduplicate by `(company, title)` and canonical `link`, and verify 10–25 roles are present.
5. **Handoff:** Report the deduplicated role count and source breakdown, then pass `data/roles.json` to **Analyst**.
