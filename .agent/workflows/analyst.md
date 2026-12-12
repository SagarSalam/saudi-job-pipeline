---
description: Agent 2 (Analyst) — Score role fit against master CV and classify contact path (direct_email vs portal_only).
---
# Analyst Workflow

## Inputs
- `data/roles.json` (from Scout)
- `data/master-cv.md` (and `data/profile.json`)

## Steps
1. **Verify Inputs:** Ensure `data/roles.json` and `data/master-cv.md` exist. If `data/master-cv.md` is missing, **STOP and ask the user**.
2. **Pre-Score & Contact Detection:**
   Run `python scripts/analyst_helper.py analyze --roles data/roles.json --cv data/master-cv.md --output data/analyzed_roles.json` to:
   - Extract any HR / hiring-manager email addresses from each job description (`direct_email` vs `portal_only` vs `unclear`).
   - Compute deterministic keyword/skill overlap against the master CV as a baseline score.
3. **Qualitative Fit Review:**
   For each role in `data/analyzed_roles.json`, refine:
   - `fit_score` (0–100) based on actual CV experience (`n8n`, `OpenAI API`, `Google Gemini API`, `JavaScript`, `React`, `Kotlin`, `Jetpack Compose`, `Flutter`, `Python`, `IT Support`)
   - `matching_evidence`: exact CV bullets/projects that support the match
   - `gaps`: missing requirements (never invent skills to fill gaps)
   - `channel`: `"direct_email"` | `"portal_only"` | `"unclear"`
   - `contact_email`: extracted email if `direct_email`, else `""`
4. **Stop Condition Check:**
   If any role has `channel == "unclear"` (neither a valid email nor an application portal link), flag it for user review before proceeding.
5. **Handoff:** Pass `data/analyzed_roles.json` to **Tailor**.
