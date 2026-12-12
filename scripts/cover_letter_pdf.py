"""Convert tailored cover_letter.md and tailored_cv.md files into clean PDFs via headless Edge/Chrome."""

import argparse
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BROWSER_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]


def find_browser() -> Path:
    """Return the first available Chromium-based browser executable."""
    for candidate in BROWSER_CANDIDATES:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Neither Microsoft Edge nor Google Chrome was found.")


def _inline_md(text: str) -> str:
    """Escape HTML and convert **bold** and *italic* markdown spans."""
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    return escaped


def cover_letter_to_html(md_text: str) -> str:
    """Render plain-text/markdown cover letter into styled HTML for PDF export."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    blocks: list[str] = []
    header_lines: list[str] = []
    body_start = 0

    for idx, line in enumerate(lines):
        if not line.strip():
            body_start = idx + 1
            break
        header_lines.append(line.strip())
    else:
        body_start = len(lines)

    if header_lines:
        name = html.escape(header_lines[0])
        rest = "<br>".join(html.escape(l) for l in header_lines[1:])
        blocks.append(f'<div class="header"><h1>{name}</h1><p class="meta">{rest}</p></div>')

    paragraphs: list[str] = []
    current: list[str] = []
    for line in lines[body_start:]:
        stripped = line.strip()
        if not stripped:
            if current:
                paragraphs.append(" ".join(current))
                current = []
        else:
            current.append(stripped)
    if current:
        paragraphs.append(" ".join(current))

    for p in paragraphs:
        escaped = html.escape(p)
        if escaped.startswith("Application:"):
            blocks.append(f'<p class="subject"><strong>{escaped}</strong></p>')
        else:
            blocks.append(f"<p>{escaped}</p>")

    body_html = "\n".join(blocks)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page {{ size: A4; margin: 22mm; }}
  body {{ font-family: "Segoe UI", Calibri, Arial, sans-serif; font-size: 11pt; line-height: 1.55; color: #1f2937; margin: 0; }}
  .header {{ border-bottom: 1.5px solid #d1d5db; padding-bottom: 10px; margin-bottom: 18px; }}
  .header h1 {{ font-size: 18pt; margin: 0 0 4px 0; color: #111827; }}
  .header .meta {{ font-size: 9.5pt; color: #4b5563; margin: 0; line-height: 1.4; }}
  p {{ margin: 0 0 12px 0; }}
  .subject {{ margin-bottom: 16px; color: #111827; }}
</style>
</head>
<body>
{body_html}
</body>
</html>"""


def cv_to_html(md_text: str) -> str:
    """Render tailored_cv.md into a clean resume HTML document for PDF export."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    in_list = False

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("<!--"):
            close_list()
            continue
        if line.startswith("# "):
            close_list()
            title = line[2:].replace("Master CV — ", "")
            out.append(f"<h1>{_inline_md(title)}</h1>")
        elif line.startswith("## "):
            close_list()
            out.append(f"<h2>{_inline_md(line[3:])}</h2>")
        elif line.startswith("### "):
            close_list()
            out.append(f"<h3>{_inline_md(line[4:])}</h3>")
        elif line.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{_inline_md(line[2:])}</li>")
        else:
            close_list()
            out.append(f"<p class=\"meta\">{_inline_md(line)}</p>")

    close_list()
    body_html = "\n".join(out)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page {{ size: A4; margin: 14mm 16mm; }}
  body {{ font-family: "Segoe UI", Calibri, Arial, sans-serif; font-size: 9.8pt; line-height: 1.42; color: #1f2937; margin: 0; }}
  h1 {{ font-size: 17pt; margin: 0 0 6px 0; color: #111827; border-bottom: 2px solid #111827; padding-bottom: 4px; }}
  h2 {{ font-size: 11.5pt; margin: 12px 0 5px 0; color: #111827; border-bottom: 1px solid #d1d5db; padding-bottom: 2px; text-transform: uppercase; letter-spacing: 0.4px; }}
  h3 {{ font-size: 10.2pt; margin: 8px 0 3px 0; color: #111827; }}
  p.meta {{ margin: 0 0 2px 0; font-size: 9.4pt; color: #374151; }}
  ul {{ margin: 2px 0 6px 18px; padding: 0; }}
  li {{ margin: 0 0 2.5px 0; }}
</style>
</head>
<body>
{body_html}
</body>
</html>"""


def render_html_to_pdf(html_content: str, pdf_path: Path, browser: Path) -> None:
    """Render HTML string to a PDF file via headless Chromium."""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_content)
        tmp_html = Path(tmp.name)

    try:
        cmd = [
            str(browser),
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path.resolve()}",
            tmp_html.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0 or not pdf_path.exists():
            raise RuntimeError(f"PDF generation failed for {pdf_path}: {res.stderr}")
    finally:
        tmp_html.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate tailored_cv.pdf and cover_letter.pdf from markdown")
    parser.add_argument("--tailored-dir", default="data/tailored", help="Directory containing per-role folders")
    parser.add_argument("--role-id", help="Optional single role ID to convert")
    args = parser.parse_args()

    browser = find_browser()
    tailored_dir = Path(args.tailored_dir)
    targets = [tailored_dir / args.role_id] if args.role_id else sorted(p for p in tailored_dir.iterdir() if p.is_dir())

    generated: list[str] = []
    for role_dir in targets:
        cl_md = role_dir / "cover_letter.md"
        if cl_md.exists():
            cl_pdf = role_dir / "cover_letter.pdf"
            render_html_to_pdf(cover_letter_to_html(cl_md.read_text(encoding="utf-8")), cl_pdf, browser)
            generated.append(str(cl_pdf))

        cv_md = role_dir / "tailored_cv.md"
        if cv_md.exists():
            cv_pdf = role_dir / "tailored_cv.pdf"
            render_html_to_pdf(cv_to_html(cv_md.read_text(encoding="utf-8")), cv_pdf, browser)
            generated.append(str(cv_pdf))

    print(json.dumps({"generated_count": len(generated), "files": generated}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
