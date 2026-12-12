"""Tailor helper: CV presence check, role workspace initialization, and grounding verification."""

import argparse
import json
import sys
from pathlib import Path


def init_tailored_dirs(analyzed_path: Path, cv_path: Path, out_dir: Path) -> dict:
    """Verify master CV exists and create per-role output directories."""
    if not cv_path.exists() or not cv_path.read_text(encoding="utf-8").strip():
        raise FileNotFoundError(f"Master CV not found or empty: {cv_path}")

    roles = json.loads(analyzed_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    created = []
    for role in roles:
        if role.get("channel") == "unclear":
            continue
        role_dir = out_dir / role["id"]
        role_dir.mkdir(parents=True, exist_ok=True)
        created.append(role["id"])
    return {"cv_verified": True, "role_dirs_ready": len(created), "role_ids": created}


def verify_tailored_artifacts(tailored_dir: Path) -> dict:
    """Verify each role directory has non-empty tailored_cv.md and cover_letter.md."""
    missing = []
    verified = []
    for role_dir in sorted(p for p in tailored_dir.iterdir() if p.is_dir()):
        cv_file = role_dir / "tailored_cv.md"
        cl_file = role_dir / "cover_letter.md"
        if not cv_file.exists() or not cv_file.read_text(encoding="utf-8").strip():
            missing.append(str(cv_file))
        elif not cl_file.exists() or not cl_file.read_text(encoding="utf-8").strip():
            missing.append(str(cl_file))
        else:
            verified.append(role_dir.name)
    return {"verified_count": len(verified), "missing": missing}


def main() -> int:
    parser = argparse.ArgumentParser(description="Tailor helper CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    init_p = sub.add_parser("init", help="Verify CV and create per-role directories")
    init_p.add_argument("--analyzed", required=True)
    init_p.add_argument("--cv", required=True)
    init_p.add_argument("--out-dir", required=True)

    ver_p = sub.add_parser("verify", help="Verify tailored CV and cover letter files")
    ver_p.add_argument("--tailored-dir", required=True)

    args = parser.parse_args()
    if args.cmd == "init":
        try:
            res = init_tailored_dirs(Path(args.analyzed), Path(args.cv), Path(args.out_dir))
            print(json.dumps(res, indent=2))
            return 0
        except FileNotFoundError as exc:
            print(json.dumps({"cv_verified": False, "error": str(exc)}, indent=2))
            return 1

    if args.cmd == "verify":
        res = verify_tailored_artifacts(Path(args.tailored_dir))
        print(json.dumps(res, indent=2))
        return 0 if not res["missing"] else 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
