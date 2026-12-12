---
description: Agent 3 (Tailor) — Generate a grounded CV and cover letter per analyzed role from the master CV.
---
# Tailor Workflow

## Inputs
- `data/analyzed_roles.json` (from Analyst)
- `data/master-cv.md` (and `data/master-cv.pdf` if present)
- `data/profile.json`

## Rules
- Follow `.agent/rules/no-fabrication.md` strictly: never invent skills, titles, companies, dates, or metrics.
- If `data/master-cv.md` is missing, **STOP and ask the user** to provide the CV file.

## Steps
1. **Verify Master CV & Initialize Folders:**
   Run `python scripts/tailor_helper.py init --analyzed data/analyzed_roles.json --cv data/master-cv.md --out-dir data/tailored` to verify the master CV exists and create `data/tailored/<role_id>/` directories.
2. **Tailor CV & Cover Letter per Role:**
   For each role in `data/analyzed_roles.json` (skipping `unclear` roles until resolved):
   - Write `data/tailored/<role_id>/tailored_cv.md`: reorder/emphasize relevant experience, projects (`Linear Task`, `AI Surrogate Clone`, `AI Support Hub`, `Social Media Automation Engine`, `Newsletter Automation`), skills, and certifications from `data/master-cv.md` that match `matched_keywords`. Keep all dates (`Mar 2024 to Present`, `Apr 2025 to Sep 2026`), titles, and company names verbatim.
   - Write `data/tailored/<role_id>/cover_letter.md`: concise 3-paragraph cover letter connecting verified CV experience to the role's requirements.
3. **Grounding Check:**
   Run `python scripts/tailor_helper.py verify --tailored-dir data/tailored --cv data/master-cv.md` to confirm all tailored artifacts exist and contain no ungrounded buzzwords or missing files.
4. **Handoff:** Pass `data/analyzed_roles.json` and `data/tailored/` to **Scribe**.
