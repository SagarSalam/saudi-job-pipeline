# Saudi Job Pipeline

An agentic, human in the loop job search and application pipeline built for Saudi Arabia roles (AI Automation, Agentic AI, Software Engineering, Android/Flutter, and IT Support).

Every external action connecting Gmail OAuth, opening browser automation, sending emails or submitting portal forms—requires explicit per item user approval.

## Pipeline Overview

```mermaid
flowchart TD
  Profile["data/profile.json and .env"] -->|"role targets and locations"| Scout["Scout"]
  Scout -->|"10 to 25 deduplicated roles"| Roles["data/roles.json"]
  Roles -->|"raw job listings"| Analyst["Analyst"]
  MasterCV["data/master-cv.md"] -->|"verified skills and experience"| Analyst
  Analyst -->|"fit scores and channels"| Analyzed["data/analyzed_roles.json"]
  Analyzed -->|"matched roles"| Tailor["Tailor"]
  MasterCV -->|"grounded CV facts"| Tailor
  Profile -->|"candidate metadata"| Tailor
  Tailor -->|"tailored_cv.md and cover_letter.md"| TailoredDir["data/tailored/role_id"]
  TailoredDir -->|"markdown documents"| PDFRenderer["PDF Renderer"]
  PDFRenderer -->|"tailored_cv.pdf and cover_letter.pdf"| TailoredDir
  Analyzed -->|"channels and contacts"| Scribe["Scribe"]
  TailoredDir -->|"role specific context"| Scribe
  Scribe -->|"outreach drafts"| DraftsDir["data/drafts"]
  Scribe -->|"pending approval items"| Queue["data/queue.json"]
  Queue -->|"queued applications"| Dispatcher["Dispatcher"]
  TailoredDir -->|"PDF attachments"| Dispatcher
  Profile -->|"contact and profile fields"| Dispatcher
  Dispatcher -->|"approved emails"| Gmail["Gmail OAuth"]
  Dispatcher -->|"approved portal forms"| Portals["Job Portals Chrome"]
  Dispatcher -->|"sent submitted or skipped"| Log["data/dispatch_log.json"]
```

- **Scout:** Discovers and deduplicates 10–25 matching Saudi Arabia tech roles from reachable job boards into `data/roles.json`.
- **Analyst:** Scores each role against `data/master-cv.md` and classifies the contact path (`direct_email`, `portal_only`, or `unclear`) in `data/analyzed_roles.json`.
- **Tailor:** Writes a grounded `tailored_cv.md` and `cover_letter.md` per role inside `data/tailored/<role_id>/` without fabricating skills or dates.
- **PDF Renderer:** Converts each role's `tailored_cv.md` and `cover_letter.md` into `tailored_cv.pdf` and `cover_letter.pdf` using headless Edge/Chrome.
- **Scribe:** Drafts concise, human-sounding outreach messages in `data/drafts/` and builds the pending-approval queue in `data/queue.json`.
- **Dispatcher:** Runs preflight checks, fills portal forms or prepares Gmail OAuth emails one by one for individual user approval, and logs results to `data/dispatch_log.json`.

## Pipeline Architecture

1. **Scout** (`.agent/workflows/scout.md`, `scripts/scout_helper.py`)  
   Discovers and deduplicates 10–25 matching roles into `data/roles.json`.
2. **Analyst** (`.agent/workflows/analyst.md`, `scripts/analyst_helper.py`)  
   Evaluates role requirements, eligibility, and application channel (`direct_email`, `portal_only`, or `unclear`) into `data/analyzed_roles.json`.
3. **Tailor** (`.agent/workflows/tailor.md`, `scripts/tailor_helper.py`)  
   Creates role-specific `tailored_cv.md` and `cover_letter.md` strictly grounded in `data/master-cv.md` and `data/profile.json` (zero fabrication).
4. **PDF Renderer** (`scripts/cover_letter_pdf.py`)  
   Converts each role's `tailored_cv.md` and `cover_letter.md` into `tailored_cv.pdf` and `cover_letter.pdf` using headless Microsoft Edge or Google Chrome.
5. **Scribe** (`.agent/workflows/scribe.md`, `scripts/scribe_helper.py`)  
   Generates concise outreach drafts (`data/drafts/<role_slug>.md`) and queues pending items in `data/queue.json`.
6. **Dispatcher** (`.agent/workflows/dispatcher.md`, `scripts/dispatcher_helper.py`)  
   Runs preflight checks, fills portal forms or prepares Gmail OAuth drafts one by one, pauses for individual user approval, and logs outcomes to `data/dispatch_log.json`.

## Project Structure

```text
saudi-job-pipeline/
├── .agent/
│   ├── rules/
│   │   ├── approval-gates.md      # OAuth-only email, connection consent, per-item approval
│   │   ├── no-fabrication.md      # Strict CV grounding, stop on missing fields
│   │   ├── pipeline-contract.md   # Stage order, deduplication, stop conditions
│   │   └── user-preferences.md    # Role-tailored PDFs, skip recordings, follow-up rules
│   └── workflows/
│       ├── run-pipeline.md        # End-to-end orchestrator (/run-pipeline)
│       ├── scout.md               # /scout
│       ├── analyst.md             # /analyst
│       ├── tailor.md              # /tailor
│       ├── scribe.md              # /scribe
│       └── dispatcher.md          # /dispatcher
├── scripts/
│   ├── scout_helper.py
│   ├── analyst_helper.py
│   ├── tailor_helper.py
│   ├── cover_letter_pdf.py
│   ├── scribe_helper.py
│   └── dispatcher_helper.py
├── .env.example
└── .gitignore
```

## Setup

1. **Copy environment template:**
   ```bash
   cp .env.example .env
   ```
   Fill in your candidate details and optional search keys in `.env` (never commit `.env`).
2. **Add your personal CV & profile (gitignored):**
   - `data/master-cv.md` (source of truth for Tailor/Scribe)
   - `data/master-cv.pdf`
   - `data/profile.json`
3. **Requirements:**
   - Python 3.10+
   - Google Chrome or Microsoft Edge (for headless PDF export and Chrome DevTools browser automation)
   - Official Gmail OAuth / MCP connector (no SMTP passwords)

## Usage

### Run via Antigravity Workflows
- Full pipeline: `/run-pipeline`
- Individual stages: `/scout`, `/analyst`, `/tailor`, `/scribe`, `/dispatcher`

### CLI Helpers
```bash
# Generate role-tailored CV & Cover Letter PDFs for all tailored roles
python scripts/cover_letter_pdf.py

# Generate PDFs for a single role
python scripts/cover_letter_pdf.py --role-id <role_slug>

# Run dispatcher preflight check
python scripts/dispatcher_helper.py preflight --queue data/queue.json --profile data/profile.json

# Mark a queued role as sent, submitted, or skipped
python scripts/dispatcher_helper.py mark-done --queue data/queue.json --log data/dispatch_log.json --id <role_id> --status submitted
```

## Safety & Privacy
- Personal files (`data/master-cv.*`, `data/profile.json`, `data/roles.json`, `data/analyzed_roles.json`, `data/tailored/`, `data/drafts/`, `data/queue.json`, `data/dispatch_log.json`) and secrets (`.env`, `.tokens/`) are excluded via `.gitignore`.
- No email is sent and no portal form is submitted without explicit individual user approval.
