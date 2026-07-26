"""The provenance half of the citation check.  Needs the PDFs; run after fetch_sources.sh.

For each source: verify the SHA-256 recorded in `sources/citations.json`.  For each
quotation: re-extract the text with BOTH pdftotext modes and confirm the quote appears on
the recorded line.  A quote that has moved is reported with its new line, because the
useful output of a provenance check is the corrected pointer, not a bare failure.

Exit 0 only if every hash matches and every quote is where the fixture says it is.

Usage:  python3 checks/check_citations_online.py
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "sources" / "pdf"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract(pdf: Path, layout: bool) -> list[str]:
    cmd = ["pdftotext"] + (["-layout"] if layout else []) + [str(pdf), "-"]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.split("\n")


def main() -> int:
    doc = json.loads((ROOT / "sources" / "citations.json").read_text())
    problems, checked = [], 0
    text: dict[str, dict[str, list[str]]] = {}

    for key, s in doc["sources"].items():
        p = PDF / s["pdf_filename"]
        if not p.exists():
            problems.append(f"{key}: {p.relative_to(ROOT)} absent -- run sources/fetch_sources.sh")
            continue
        got = sha256(p)
        if got != s["pdf_sha256"]:
            problems.append(f"{key}: sha256 mismatch\n    recorded {s['pdf_sha256']}\n"
                            f"    on disk  {got}\n    (arXiv revises papers; a mismatch means "
                            f"you have a different version, and the line numbers below will move)")
            continue
        text[key] = {"plain": extract(p, False), "layout": extract(p, True)}
        probe = s.get("title_probe")
        if probe and not any(probe in l for l in text[key]["plain"] + text[key]["layout"]):
            problems.append(f"{key}: its own title fragment {probe!r} is not in the PDF")

    for c in doc["citations"]:
        if c["source"] not in text:
            continue
        for mode in ("plain", "layout"):
            want = c.get(f"line_{mode}")
            if want is None:
                # an entry with no line in EITHER extraction is a defect, not a skip;
                # silently passing over it is how an unresolved citation ships
                if c.get("line_plain") is None and c.get("line_layout") is None:
                    problems.append(f"{c['id']}: unresolved in both extractions")
                continue
            checked += 1
            lines = text[c["source"]][mode]
            here = lines[want - 1] if 0 < want <= len(lines) else ""
            if c["quote"] not in here:
                found = [i + 1 for i, l in enumerate(lines) if c["quote"] in l]
                problems.append(
                    f"{c['id']} ({mode}): not at line {want}"
                    + (f"; it is at {found[0]} -- update the fixture with "
                       f"checks/build_citations.py" if found
                       else "; and not anywhere in this extraction"))

    if problems:
        print(f"CITATION PROVENANCE FAILED ({len(problems)} problem(s)):")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"{len(text)} PDFs hash-verified; {checked} quote/line pairs located exactly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
