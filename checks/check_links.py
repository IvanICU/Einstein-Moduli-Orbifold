"""Every link resolves: markdown targets exist, and every PDF anchor is a real destination.

WHY THIS EXISTS.  The artifact's reading path was, until this was written, a *conceptual*
funnel and not a navigable one: the paper had zero outbound hyperlinks, and four of the six
markdown surfaces had zero links of any kind -- they named files as plain text.  Adding the
links fixed that, and immediately created a new way to rot, because a link is a prose
reference to a location and this artifact has already been burned twice by prose references
to locations: section numbers that moved, and citation line numbers that pointed into a text
extraction that was never shipped.

So the links are checked from the moment they exist rather than after they break.

Two things are verified:

  1. every relative markdown link target exists on disk;
  2. every `atlas.pdf#nameddest=X` anchor is a destination the built PDF actually exposes,
     read out of the PDF with `pdfinfo -dests` -- not out of the LaTeX source, because what
     matters is what a reader's viewer can reach.

The second is the one that matters: `\\label{sec:closure}` alone does NOT create an
externally addressable destination in pdfTeX output.  It needs `\\hypertarget`, and the day
someone adds a section without one, the link from README will silently land on page 1.

Usage:  python3 checks/check_links.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "paper" / "atlas.pdf"

MD = ["README.md", "REPORT.md", "RESULTS.md", "RETRACTIONS.md", "ATLAS.md",
      "LIMITS.md", "COMPUTING_C.md", "SEAL.md", "THIRD_PARTY.md",
      "sources/pdf/README.md"]

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def pdf_destinations() -> set[str]:
    out = subprocess.run(["pdfinfo", "-dests", str(PDF)], capture_output=True, text=True)
    if out.returncode != 0:
        return set()
    return set(re.findall(r'"([^"]+)"', out.stdout))


def main() -> int:
    if not PDF.exists():
        print(f"missing {PDF}", file=sys.stderr)
        return 2
    dests = pdf_destinations()
    problems, n_links, n_anchors = [], 0, 0

    for fname in MD:
        f = ROOT / fname
        if not f.exists():
            problems.append(f"{fname}: absent, but listed as a reader-facing surface")
            continue
        for i, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
            for target in LINK.findall(line):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                n_links += 1
                path, _, frag = target.partition("#")
                base = (f.parent / path).resolve() if path else f.resolve()
                if path and not base.exists():
                    problems.append(f"{fname}:{i} links to {path!r}, which does not exist")
                    continue
                if frag.startswith("nameddest="):
                    anchor = frag[len("nameddest="):]
                    n_anchors += 1
                    if anchor not in dests:
                        problems.append(
                            f"{fname}:{i} links to anchor {anchor!r}, which the built PDF does "
                            f"not expose. A \\label alone is not enough -- the section needs "
                            f"\\hypertarget{{{anchor}}}{{}}.")

    # and the reverse direction: the paper's own outbound file links
    tex = (ROOT / "paper" / "atlas.tex").read_text()
    # skip LaTeX comment lines: the macro's own definition comment mentions \file{X}
    body = "\n".join(l for l in tex.splitlines() if not l.lstrip().startswith("%"))
    for target in set(re.findall(r"\\file\{([^}]+)\}", body)):
        n_links += 1
        if not (ROOT / target.replace("\\_", "_")).exists():
            problems.append(f"paper/atlas.tex: \\file{{{target}}} does not exist")

    if problems:
        print(f"LINK CHECK FAILED ({len(problems)}):")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"{n_links} links resolve; {n_anchors} PDF anchors exist among "
          f"{len(dests)} destinations the built PDF exposes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
