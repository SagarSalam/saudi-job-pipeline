"""Scribe helper: outreach style linter and dispatch queue builder."""

import argparse
import json
import re
import sys
from pathlib import Path

BANNED_PHRASES = [
    "synergy", "rockstar", "ninja", "guru", "passionate", "leverage",
    "dynamic", "results-driven", "dear hiring manager", "to whom it may concern",
    "i am writing to express my interest", "hit the ground running",
]


def lint_draft(text: str) -> list[str]:
    """Check outreach draft for exclamation marks and banned template/buzzword phrases."""
    issues = []
    if "!" in text:
        issues.append("Contains exclamation mark (!).")
    lower = text.lower()
    for phrase in BANNED_PHRASES:
        if re.search(rf"\b{re.escape(phrase)}\b", lower):
            issues.append(f"Contains banned phrase: '{phrase}'.")
    if len(text.split()) > 180:
        issues.append(f"Draft too long ({len(text.split())} words; keep under 180).")
    return issues


def parse_draft(draft_text: str) -> tuple[str, str]:
    """Extract Subject line and body from a draft markdown file."""
    lines = draft_text.strip().splitlines()
    subject = ""
    body_lines = []
    for idx, line in enumerate(lines):
        if idx == 0 and line.lower().startswith("subject:"):
            subject = line.split(":", 1)[1].strip()
        else:
            body_lines.append(line)
    return subject, "\n".join(body_lines).strip()


def build_queue(analyzed_path: Path, drafts_dir: Path, tailored_dir: Path, output_path: Path) -> dict:
    """Lint all drafts and construct data/queue.json with pending_approval status."""
    roles = json.loads(analyzed_path.read_text(encoding="utf-8"))
    queue = []
    lint_errors = {}

    for role in roles:
        if role.get("channel") == "unclear":
            continue
        rid = role["id"]
        draft_file = drafts_dir / f"{rid}.md"
        if not draft_file.exists():
            lint_errors[rid] = [f"Missing draft file: {draft_file}"]
            continue
        raw = draft_file.read_text(encoding="utf-8")
        issues = lint_draft(raw)
        if issues:
            lint_errors[rid] = issues
            continue
        subject, body = parse_draft(raw)
        queue.append({
            "id": rid,
            "title": role["title"],
            "company": role["company"],
            "channel": role["channel"],
            "contact_email": role.get("contact_email", ""),
            "link": role["link"],
            "subject": subject,
            "body": body,
            "tailored_cv": str(tailored_dir / rid / "tailored_cv.md"),
            "cover_letter": str(tailored_dir / rid / "cover_letter.md"),
            "status": "pending_approval",
        })

    output_path.write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"queued_count": len(queue), "lint_errors": lint_errors}


def main() -> int:
    parser = argparse.ArgumentParser(description="Scribe helper CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    bq = sub.add_parser("build-queue", help="Lint drafts and build dispatch queue")
    bq.add_argument("--analyzed", required=True)
    bq.add_argument("--drafts-dir", required=True)
    bq.add_argument("--tailored-dir", required=True)
    bq.add_argument("--output", required=True)

    args = parser.parse_args()
    if args.cmd == "build-queue":
        res = build_queue(Path(args.analyzed), Path(args.drafts_dir), Path(args.tailored_dir), Path(args.output))
        print(json.dumps(res, indent=2))
        return 0 if not res["lint_errors"] else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
