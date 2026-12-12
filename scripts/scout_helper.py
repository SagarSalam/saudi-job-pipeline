"""Scout helper: source reachability check and role deduplication/validation."""

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PUBLIC_SOURCES = {
    "remoteok": "https://remoteok.com/api",
    "weworkremotely": "https://weworkremotely.com",
    "indeed_sa": "https://sa.indeed.com",
    "naukrigulf": "https://www.naukrigulf.com",
}

LOGIN_GATED_SOURCES = {
    "linkedin": "https://www.linkedin.com/jobs/",
    "bayt": "https://www.bayt.com/en/saudi-arabia/jobs/",
    "gulftalent": "https://www.gulftalent.com/saudi-arabia/jobs",
}

REQUIRED_FIELDS = ("id", "title", "company", "location", "link", "posted_date", "source", "description")


def canonicalize_url(url: str) -> str:
    """Strip common tracking query parameters for deduplication."""
    parsed = urllib.parse.urlsplit(url.strip())
    query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=False)
    filtered = [(k, v) for k, v in query if not k.lower().startswith(("utm_", "ref", "trk", "fbclid", "gclid"))]
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc.lower(), parsed.path.rstrip("/"), urllib.parse.urlencode(filtered), ""))


def make_role_id(company: str, title: str, link: str) -> str:
    """Create a deterministic slug ID for a role."""
    base = re.sub(r"[^a-z0-9]+", "-", f"{company}-{title}".lower()).strip("-")[:48]
    digest = hashlib.sha1(link.encode("utf-8")).hexdigest()[:6]
    return f"{base}-{digest}"


def check_sources(timeout: int = 8) -> dict:
    """Check HTTP reachability of public sources without login."""
    results = {"reachable_no_login": [], "blocked_or_unreachable": [], "requires_login": list(LOGIN_GATED_SOURCES.keys())}
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    for name, url in PUBLIC_SOURCES.items():
        req = urllib.request.Request(url, headers=headers, method="HEAD")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                results["reachable_no_login"].append({"source": name, "url": url, "status": resp.status})
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403, 405, 429):
                results["blocked_or_unreachable"].append({"source": name, "url": url, "status": exc.code})
            else:
                results["blocked_or_unreachable"].append({"source": name, "url": url, "status": exc.code})
        except Exception as exc:
            results["blocked_or_unreachable"].append({"source": name, "url": url, "error": str(exc)})
    return results


def deduplicate_and_validate(roles: list[dict], min_roles: int = 10, max_roles: int = 25) -> tuple[list[dict], list[str]]:
    """Deduplicate roles by (company, title) and canonical link; validate required fields."""
    errors = []
    seen_keys = set()
    seen_links = set()
    cleaned = []

    for idx, role in enumerate(roles):
        missing = [f for f in REQUIRED_FIELDS if f != "id" and not str(role.get(f, "")).strip()]
        if missing:
            errors.append(f"Role index {idx} missing required fields: {missing}")
            continue

        canon_link = canonicalize_url(role["link"])
        norm_key = (
            re.sub(r"\s+", " ", role["company"].strip().lower()),
            re.sub(r"\s+", " ", role["title"].strip().lower()),
        )
        if canon_link in seen_links or norm_key in seen_keys:
            continue

        seen_links.add(canon_link)
        seen_keys.add(norm_key)

        item = dict(role)
        item["link"] = canon_link
        if not item.get("id"):
            item["id"] = make_role_id(item["company"], item["title"], canon_link)
        cleaned.append(item)
        if len(cleaned) >= max_roles:
            break

    if len(cleaned) < min_roles:
        errors.append(f"Only {len(cleaned)} unique valid roles found (minimum target: {min_roles}).")

    return cleaned, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Scout helper CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check-sources", help="Check which public job boards are reachable without login")

    val_p = sub.add_parser("validate", help="Deduplicate and validate roles JSON")
    val_p.add_argument("--input", required=True, help="Path to roles.json")
    val_p.add_argument("--min-roles", type=int, default=10)
    val_p.add_argument("--max-roles", type=int, default=25)
    val_p.add_argument("--in-place", action="store_true", help="Write deduplicated list back to input file")

    args = parser.parse_args()
    if args.cmd == "check-sources":
        print(json.dumps(check_sources(), indent=2))
        return 0

    if args.cmd == "validate":
        path = Path(args.input)
        data = json.loads(path.read_text(encoding="utf-8"))
        cleaned, errors = deduplicate_and_validate(data, args.min_roles, args.max_roles)
        if args.in_place:
            path.write_text(json.dumps(cleaned, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({"unique_count": len(cleaned), "errors": errors}, indent=2))
        return 0 if not errors else 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
