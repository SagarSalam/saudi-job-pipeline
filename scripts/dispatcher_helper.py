"""Dispatcher helper: preflight checks, individual queue item formatting, and dispatch logging."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def preflight(queue_path: Path, profile_path: Path) -> dict:
    """Check pending queue items and missing profile/CV prerequisites."""
    queue = json.loads(queue_path.read_text(encoding="utf-8")) if queue_path.exists() else []
    profile = json.loads(profile_path.read_text(encoding="utf-8")) if profile_path.exists() else {}

    pending = [item for item in queue if item.get("status") == "pending_approval"]
    missing_profile = [k for k in ("email", "linkedin_url") if not str(profile.get(k, "")).strip()]
    pdf_path = Path(profile.get("master_cv_pdf", "data/master-cv.pdf"))
    pdf_present = pdf_path.exists()

    return {
        "pending_count": len(pending),
        "direct_email_count": sum(1 for i in pending if i.get("channel") == "direct_email"),
        "portal_only_count": sum(1 for i in pending if i.get("channel") == "portal_only"),
        "missing_profile_fields": missing_profile,
        "master_cv_pdf_present": pdf_present,
    }


def mark_done(queue_path: Path, log_path: Path, role_id: str, status: str) -> dict:
    """Update a single item's status in queue.json and append to dispatch_log.json."""
    if status not in ("sent", "submitted", "skipped"):
        raise ValueError(f"Invalid status: {status}")

    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    updated_item = None
    for item in queue:
        if item.get("id") == role_id:
            item["status"] = status
            item["updated_at"] = datetime.now(timezone.utc).isoformat()
            updated_item = item
            break

    if not updated_item:
        raise KeyError(f"Role ID not found in queue: {role_id}")

    queue_path.write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")

    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
    log.append({
        "id": role_id,
        "company": updated_item.get("company"),
        "title": updated_item.get("title"),
        "channel": updated_item.get("channel"),
        "status": status,
        "timestamp": updated_item["updated_at"],
    })
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"id": role_id, "status": status, "log_entries": len(log)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Dispatcher helper CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    pre_p = sub.add_parser("preflight", help="Check pending items and profile readiness")
    pre_p.add_argument("--queue", required=True)
    pre_p.add_argument("--profile", required=True)

    md_p = sub.add_parser("mark-done", help="Mark one item as sent/submitted/skipped")
    md_p.add_argument("--queue", required=True)
    md_p.add_argument("--log", required=True)
    md_p.add_argument("--id", required=True)
    md_p.add_argument("--status", required=True, choices=["sent", "submitted", "skipped"])

    args = parser.parse_args()
    if args.cmd == "preflight":
        print(json.dumps(preflight(Path(args.queue), Path(args.profile)), indent=2))
        return 0
    if args.cmd == "mark-done":
        print(json.dumps(mark_done(Path(args.queue), Path(args.log), args.id, args.status), indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
