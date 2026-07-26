"""Generate `sources/citations.json` from the primary PDFs -- author step, needs the PDFs.

WHY.  The source repository cites its sources by LINE NUMBER into text extractions,
e.g. "survey.txt l.1479" for Theorem 6.13.  Two things were wrong with that, and both
were found only by checking:

  * The repository ships `pdftotext survey.pdf` (2578 lines).  Line 1479 there is a
    Lichnerowicz eigenvalue statement.  Theorem 6.13 is at line 1479 of
    `pdftotext -layout survey.pdf` (2819 lines) -- a DIFFERENT extraction, which the
    repository does not ship and never named.  Same for the Nagy citations.
    The Vakil citations resolve in the shipped plain extraction.  So the project mixed
    two extractions and recorded neither command.
  * Every quote was nevertheless verbatim correct.  The attributions were sound; only
    the pointers were unusable.

So this artifact does not cite line numbers.  It cites QUOTES, and records for each
one the sha256 of the PDF it came from and the line it lands on in BOTH extractions,
computed here.  `checks/check_citations.py` then re-verifies, and a reader without the
PDFs still gets the structural half of the check (see that file).

Usage:  python3 checks/build_citations.py /path/to/pdf/dir
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (key, pdf filename, public identifier, citation, title_probe)
# `title_probe` is a verbatim fragment of the paper's own title line.  It is asserted
# against the extraction, because the first version of this list carried an INVENTED
# title for arXiv:2102.07168 ("Destabilising compact warped product Einstein manifolds")
# and an invented author order for the survey.  A bibliography is a claim like any
# other; this is the check that can fail.
SOURCES = [
    ("survey", "survey.pdf", "arXiv:2507.18463v3",
     "P. Schwahn, U. Semmelmann, 'Einstein metrics, their moduli spaces and stability', "
     "arXiv:2507.18463v3 [math.DG], 15 Jun 2026",
     "Einstein metrics, their moduli"),
    ("vakil", "vakil_murphy.pdf", "arXiv:math/0411469v1",
     "R. Vakil, 'Murphy's law in algebraic geometry: badly-behaved deformation spaces', "
     "arXiv:math/0411469v1 [math.AG], 22 Nov 2004; Invent. Math. 164 (2006)",
     "MURPHY"),
    ("nagy", "nagy_2606.04501.pdf", "arXiv:2606.04501v1",
     "P.-A. Nagy, 'Third order Einstein deformations for Kahler-Einstein metrics', "
     "arXiv:2606.04501v1 [math.DG], 3 Jun 2026",
     "THIRD ORDER EINSTEIN DEFORMATIONS"),
    ("hss", "2412.08770.pdf", "arXiv:2412.08770v2",
     "S. J. Hall, P. Schwahn, U. Semmelmann, 'Sandwich operators and Einstein deformations "
     "of compact symmetric spaces related to Jordan algebras', arXiv:2412.08770v2 [math.DG], "
     "16 Jan 2025",
     "Sandwich operators and Einstein"),
    ("bhmw", "2102.07168.pdf", "arXiv:2102.07168v2",
     "W. Batat, S. J. Hall, T. Murphy, J. Waldron, 'Rigidity of SU_n-type symmetric spaces', "
     "arXiv:2102.07168v2 [math.DG], 20 Nov 2021",
     "RIGIDITY OF SU"),
]

# (id, source key, verbatim quote, what this artifact uses it FOR)
# Quotes are short and are the only text reproduced from the sources.
CITATIONS = [
    ("Q.OPEN", "survey",
     "Is the Einstein moduli space always (locally) an orbifold?",
     "the question this atlas is about; stated open by the survey"),
    ("Q.NOEXAMPLE", "survey",
     "currently no example is known where the moduli space has a",
     "novelty of the dimension-four candidate: the survey certifies the absence"),
    ("Q.WORSE", "survey",
     "worse than orbifold singularity.",
     "the survey's own phrase for the target of Part II"),
    ("Q.THM613", "survey",
     "6.13 Theorem. If dim M = 4, any K",
     "Lemma EXH is the survey's Theorem 6.13, not a new hypothesis"),
    ("Q.613APPLIED", "survey",
     "consequence of Theorem 6.13, the corresponding IED are also",
     "the obstructed-complex-implies-obstructed-Einstein mechanism is the survey's"),
    ("Q.HOLRIGID", "survey",
     "This is true in dimension four, but in contrast",
     "holonomy rigidity holds in dim 4 and is open in general"),
    ("Q.ORBDEF", "survey",
     "a manifold, the moduli space will be an orbifold with local group Isom(g)",
     "the definition of 'orbifold' this atlas certifies against"),
    ("Q.FIVEFAM", "survey",
     "9.8 Theorem. The simply connected, irreducible symmetric spaces of compact type fall",
     "the five families with infinitesimal Einstein deformations"),
    ("Q.DWW", "survey",
     "admitting nonintegrable ICD or IED?",
     "the Dai-Wang-Wei open question that shares the hypothesis H"),
    ("Q.COR222", "survey",
     "2.22 Corollary. Let (M, g) be Einstein with Einstein constant E, and not isometric to",
     "the exact sequence the instrument's multiplicity formula is read off, and the source "
     "of the standard-sphere hypothesis. It is Corollary 2.22, NOT 2.21: 2.21 is a Theorem "
     "carrying a different sequence and no sphere hypothesis, and this artifact cited 2.21 "
     "in six places until an adversarial reader checked the number"),
    ("Q.EPSISG", "survey",
     "= g as a G-module",
     "the published dim K_g values follow from this, not from Thm 9.8, which lists the five "
     "families and states no dimension at all"),
    ("Q.SWEETSPOT", "survey",
     "seems to be a sweet spot between the stronger",
     "why the Einstein condition rather than a stronger or weaker curvature condition"),
    ("Q.NOTUNDERSTOOD", "survey",
     "The solution space of the Einstein equation is generally not well understood",
     "why only the LOCAL question is tractable"),
    ("Q.QKSTABLE", "survey",
     "scalar curvature is strictly stable.",
     "quaternion-Kahler with E<0 has no infinitesimal Einstein deformations at all"),
    ("Q.SPECIALHOL", "survey",
     "It follows that the connected component of g in E is an",
     "special holonomy: the moduli component is an orbifold (Goto, Nordstrom)"),
    ("Q.THIRDVAR", "survey",
     "3.14 Theorem. Let g be Einstein, with Einstein constant E",
     "the third variation of the Einstein-Hilbert functional"),
    ("Q.M2A", "vakil",
     "M2a. the versal deformation spaces of smooth surfaces (with very ample canonical bundle)",
     "very ample K on Vakil's surface, hence Aubin-Yau negative Kahler-Einstein"),
    ("Q.M3", "vakil",
     "We use S",
     "M3 extends the construction to every complex dimension d > 2"),
    ("Q.NAGY12", "nagy",
     "Theorem 1.2. Let",
     "the third-order Einstein obstruction equals the second-order complex one"),
    ("Q.NAGYCONJ", "nagy",
     "Conjecture 1.1",
     "the hypothesis H of Theorem B is Nagy's Conjecture 1.1"),
]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract(pdf: Path, layout: bool) -> tuple[list[str], int]:
    """Return (lines addressable by `sed -n Np`, newline count as `wc -l` reports it).

    pdftotext ends its output with "\n\n\x0c" -- no final newline -- so the two
    counts differ by one on every file here.  Both are reported rather than picked,
    because a reader who checks one against the other should find them explained.
    """
    cmd = ["pdftotext"] + (["-layout"] if layout else []) + [str(pdf), "-"]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return out.stdout.split("\n"), out.stdout.count("\n")


def find(lines: list[str], quote: str) -> list[int]:
    return [i + 1 for i, ln in enumerate(lines) if quote in ln]


def main() -> int:
    pdf_dir = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "sources" / "pdf")
    poppler = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True)
    poppler_v = (poppler.stderr + poppler.stdout).strip().split("\n")[0]

    src_meta, extractions, bad_titles = {}, {}, []
    for key, fn, ident, label, title_probe in SOURCES:
        pdf = pdf_dir / fn
        if not pdf.exists():
            print(f"  MISSING {pdf}", file=sys.stderr)
            continue
        src_meta[key] = {
            "identifier": ident, "citation": label, "pdf_filename": fn,
            "pdf_sha256": sha256(pdf), "pdf_bytes": pdf.stat().st_size,
            "extraction_plain": f"pdftotext {fn} -",
            "extraction_layout": f"pdftotext -layout {fn} -",
        }
        plain, plain_nl = extract(pdf, False)
        layout, layout_nl = extract(pdf, True)
        extractions[key] = {"plain": plain, "layout": layout}
        src_meta[key]["wc_l_plain"] = plain_nl
        src_meta[key]["wc_l_layout"] = layout_nl
        title_hits = find(plain, title_probe) or find(layout, title_probe)
        src_meta[key]["title_probe"] = title_probe
        src_meta[key]["title_probe_line"] = title_hits[0] if title_hits else None
        if not title_hits:
            bad_titles.append(key)
            print(f"  TITLE MISMATCH {key}: {title_probe!r} not in its own PDF", file=sys.stderr)

    cites, unresolved = [], 0
    for cid, skey, quote, use in CITATIONS:
        rec = {"id": cid, "source": skey, "quote": quote, "used_for": use}
        if skey in extractions:
            for mode in ("plain", "layout"):
                hits = find(extractions[skey][mode], quote)
                rec[f"line_{mode}"] = hits[0] if hits else None
                rec[f"hits_{mode}"] = len(hits)
            if rec["line_plain"] is None and rec["line_layout"] is None:
                unresolved += 1
                print(f"  UNRESOLVED {cid}: quote not found in either extraction", file=sys.stderr)
        cites.append(rec)

    doc = {
        "generated_by": "checks/build_citations.py",
        "poppler": poppler_v,
        "note": ("Line numbers are OUTPUTS of this script, not inputs. The quote is the "
                 "citation; the line numbers are conveniences that differ between the two "
                 "extraction commands, which is exactly the defect this file replaces."),
        "sources": src_meta,
        "citations": cites,
    }
    out = ROOT / "sources" / "citations.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {out}  sources={len(src_meta)} citations={len(cites)} "
          f"unresolved={unresolved} bad_titles={len(bad_titles)}")
    return 1 if (unresolved or bad_titles) else 0


if __name__ == "__main__":
    sys.exit(main())
