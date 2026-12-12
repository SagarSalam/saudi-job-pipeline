"""Analyst helper: deterministic CV skill overlap scoring and contact channel detection."""

import argparse
import json
import re
import sys
from pathlib import Path

EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")

CV_KEYWORDS = [
    "n8n", "automation", "openai", "gemini", "genai", "agent", "agentic",
    "javascript", "react", "python", "kotlin", "java", "jetpack compose",
    "android", "flutter", "firebase", "api", "webhook", "vector", "zapier",
    "make.com", "linear", "it support", "ticketing", "git", "sql",
]


def detect_channel(description: str, link: str) -> tuple[str, str]:
    """Classify role channel as direct_email, portal_only, or unclear."""
    emails = [e for e in EMAIL_RE.findall(description or "") if not e.lower().endswith((".png", ".jpg", ".svg"))]
    if emails:
        return "direct_email", emails[0]
    if link and link.startswith(("http://", "https://")):
        return "portal_only", ""
    return "unclear", ""


def score_role(role: dict, cv_text: str) -> dict:
    """Compute baseline fit score and matched keywords against master CV."""
    haystack = f"{role.get('title', '')} {role.get('description', '')}".lower()
    cv_lower = cv_text.lower()

    matched = [kw for kw in CV_KEYWORDS if kw in haystack and kw in cv_lower]
    base_score = min(100, 30 + len(matched) * 10) if matched else 25

    channel, contact_email = detect_channel(role.get("description", ""), role.get("link", ""))
    return {
        **role,
        "fit_score": base_score,
        "matched_keywords": matched,
        "channel": channel,
        "contact_email": contact_email,
    }


def analyze_roles(roles: list[dict], cv_text: str) -> list[dict]:
    """Analyze and sort roles descending by fit_score."""
    analyzed = [score_role(r, cv_text) for r in roles]
    analyzed.sort(key=lambda r: r["fit_score"], reverse=True)
    return analyzed


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyst helper CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    an_p = sub.add_parser("analyze", help="Analyze roles against master CV")
    an_p.add_argument("--roles", required=True)
    an_p.add_argument("--cv", required=True)
    an_p.add_argument("--output", required=True)

    args = parser.parse_args()
    if args.cmd == "analyze":
        roles = json.loads(Path(args.roles).read_text(encoding="utf-8"))
        cv_text = Path(args.cv).read_text(encoding="utf-8")
        analyzed = analyze_roles(roles, cv_text)
        Path(args.output).write_text(json.dumps(analyzed, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({"analyzed_count": len(analyzed), "direct_email": sum(1 for r in analyzed if r["channel"] == "direct_email"), "portal_only": sum(1 for r in analyzed if r["channel"] == "portal_only"), "unclear": sum(1 for r in analyzed if r["channel"] == "unclear")}, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
