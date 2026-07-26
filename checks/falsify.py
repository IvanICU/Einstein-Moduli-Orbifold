"""Falsify the checker.  For every check, plant a violation it should catch and confirm
it fires.  A check that still passes on its own violation is not a check -- it is
decoration, and decoration manufactures confidence, which is worse than no check at all.

Each mutation is applied to a full COPY of the artifact in a temporary directory, the
handle is run there, and the check is required to report FAIL.  The artifact itself is
never modified.  The strip/provenance gates are falsified too, not only the numeric ones:
a corrupted citation fixture, a renamed script, an unfrozen reference and a doctored
ledger each get their own mutation.

Usage:  python3 checks/falsify.py
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------- the mutations
def m_c2_instrument(d: Path) -> None:
    """Corrupt one published value the live run is compared against."""
    p = d / "reference" / "ied_atlas_12.txt"
    t = p.read_text().replace("  Gr₂(C⁴)                  yes       2      2     1        15         15  ✓",
                              "  Gr₂(C⁴)                  yes       2      2     1        16         16  ✓")
    p.write_text(t)


def m_c3_representation(d: Path) -> None:
    """Make the exact e6 plethysm return the wrong multiplicity.

    `multiplicity()` is the Brauer-formula alternating sum; shifting its result by one is
    the smallest change that moves dim Hom(Sym^3 e6, e6) off 1.  Patching the DEFINITION
    (rather than rebinding the name afterwards, which the module's internal call sites
    would ignore) is what makes this mutation bite.
    """
    p = d / "scripts" / "exp008_e6_multiplicity.py"
    t = p.read_text()
    old = "def multiplicity(A, wmult, theta):"
    assert old in t, "exp008 no longer defines multiplicity(); update this mutation"
    t = t.replace(old, old + "\n    return _planted_multiplicity(A, wmult, theta) + 1\n\n\n"
                        "def _planted_multiplicity(A, wmult, theta):", 1)
    p.write_text(t)


def m_c4_reference(d: Path) -> None:
    """Silently weaken a baked verdict the paper quotes."""
    p = d / "reference" / "e6f4_entry_control.txt"
    p.write_text(p.read_text().replace("computed dim K_g = 78", "computed dim K_g = 77"))


def m_c5_generated(d: Path) -> None:
    """Hand-edit a generated table, the classic stale-number failure."""
    p = d / "paper" / "generated" / "numbers.tex"
    p.write_text(p.read_text().replace("\\newcommand{\\NumClaims}{281}",
                                       "\\newcommand{\\NumClaims}{300}"))


def m_c6_ledger(d: Path) -> None:
    """Doctor the ledger so a retraction disappears."""
    p = d / "ledger" / "ledger_retraction.csv"
    lines = p.read_text().splitlines()
    p.write_text("\n".join(lines[:-1]) + "\n")


def m_c6_ledger_hide_defect(d: Path) -> None:
    """Strip the positive controls off the high-confidence live claims.  C6 asserts that
    all of them carry one; this is the mutation that makes that assertion earn its keep."""
    import csv
    cp = d / "ledger" / "ledger_claim.csv"
    ctl = d / "ledger" / "ledger_control.csv"
    with cp.open(newline="") as fh:
        claims = list(csv.DictReader(fh))
    weak = {c["id"] for c in claims
            if c["status"] == "live" and int(c["d_level"] or 0) >= 7}
    with ctl.open(newline="") as fh:
        rdr = csv.DictReader(fh)
        rows, fields = list(rdr), rdr.fieldnames
    for r in rows:
        if r["claim_id"] in weak and r["kind"] == "positive" and r["result"] == "pass":
            r["result"] = "unrun"
    with ctl.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def _unused_old_hide_defect(d: Path) -> None:
    """Superseded: added fake passing controls, which C6 no longer keys on."""
    import csv
    cp = d / "ledger" / "ledger_claim.csv"
    ctl = d / "ledger" / "ledger_control.csv"
    with cp.open(newline="") as fh:
        claims = list(csv.DictReader(fh))
    with ctl.open(newline="") as fh:
        rdr = csv.DictReader(fh)
        rows, fields = list(rdr), rdr.fieldnames
    next_id = max(int(r["id"]) for r in rows) + 1
    for c in claims:
        if c["status"] == "live" and int(c["d_level"] or 0) >= 7:
            rows.append({**{f: "" for f in fields}, "id": next_id, "claim_id": c["id"],
                         "kind": "positive", "result": "pass",
                         "instrument": "planted", "description": "planted"})
            next_id += 1
    with ctl.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def m_c7_untagged_quote(d: Path) -> None:
    """Display a source quotation with an id the fixture does not know."""
    p = d / "paper" / "atlas.tex"
    p.write_text(p.read_text().replace("\\begin{sourcequote}{Q.THM613}",
                                       "\\begin{sourcequote}{Q.INVENTED}", 1))


def m_c7_swapped_body(d: Path) -> None:
    """Keep a verified citation id, replace the sentence under it with an invented claim.
    This is attribution laundering, and C7 matched only identifiers until an adversarial
    reader did exactly this and was told `ok`."""
    p = d / "paper" / "atlas.tex"
    src = p.read_text()
    old = "``6.13 Theorem."
    assert old in src, "the paper no longer displays Q.THM613; update this mutation"
    i = src.index(old)
    j = src.index("''", i) + 2
    p.write_text(src[:i] + "``Every Einstein moduli germ in every dimension is an "
                           "orbifold, as the present author has shown.''" + src[j:])


def m_c7_citation(d: Path) -> None:
    """Break a quotation's provenance: keep the id, lose the location."""
    p = d / "sources" / "citations.json"
    doc = json.loads(p.read_text())
    for c in doc["citations"]:
        if c["id"] == "Q.THM613":
            c["line_plain"] = None
            c["line_layout"] = None
    p.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def m_c7_uncited_source(d: Path) -> None:
    """Ship a source nothing cites -- bibliography padding."""
    p = d / "sources" / "citations.json"
    doc = json.loads(p.read_text())
    doc["sources"]["ghost"] = {"identifier": "arXiv:0000.00000", "citation": "A. Ghost, 'Padding'",
                               "pdf_filename": "ghost.pdf", "pdf_sha256": "0" * 64,
                               "pdf_bytes": 0, "extraction_plain": "", "extraction_layout": "",
                               "wc_l_plain": 0, "wc_l_layout": 0,
                               "title_probe": "", "title_probe_line": None}
    p.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def m_c8_unfreeze(d: Path) -> None:
    """Remove the freeze on the published reference."""
    p = d / "scripts" / "artifact_paths.py"
    t = p.read_text()
    t = t.replace("    if _under(p, REFERENCE):", "    if False and _under(p, REFERENCE):")
    p.write_text(t)


def m_c9_missing_path(d: Path) -> None:
    """Make the paper name a file that does not exist."""
    p = d / "paper" / "atlas.tex"
    src = p.read_text()
    old_path = "reference/ied_atlas_12.txt"
    assert old_path in src, "the paper no longer names this file; update the mutation"
    p.write_text(src.replace(old_path, "reference/ied_atlas_99.txt", 1))


def m_c9_stray_script(d: Path) -> None:
    """Add a script that is neither baked nor declared a library."""
    (d / "scripts" / "leftover_scratch.py").write_text("print('unaccounted for')\n")


def m_c10_break_null(d: Path) -> None:
    """Make the multiplicity layer unable to return null, by restoring the +1 floor
    the null test originally (wrongly) predicted."""
    p = d / "checks" / "null_test.py"
    t = p.read_text().replace("    return max(0, (n_p + n_h) - (q_p + q_h) + 1), (n_p, n_h, q_p, q_h)",
                              "    return max(1, (n_p + n_h) - (q_p + q_h) + 1), (n_p, n_h, q_p, q_h)")
    p.write_text(t)


def m_c10_break_gate(d: Path) -> None:
    """Loosen the structural gates until noise passes them."""
    p = d / "checks" / "null_test.py"
    p.write_text(p.read_text().replace("TOL = 1e-8", "TOL = 1e+9"))


def m_c11_stale_number(d: Path) -> None:
    """Let a number in the README drift away from the thing it describes.  This is the
    exact defect a cold reader found four instances of, in the prose ABOUT the checks --
    the one surface the checks were not watching."""
    p = d / "README.md"
    src = p.read_text()
    old = "**the ledger**: 281 claims"
    assert old in src, "the README no longer states the claim count; update this mutation"
    p.write_text(src.replace(old, "**the ledger**: 999 claims", 1))


def m_c12_break_exact_count(d: Path) -> None:
    """Starve the multistart solver back to the budget at which it silently undercounted:
    69 rays where C(8,4) = 70.  Before the closed forms were asserted, this was invisible."""
    p = d / "scripts" / "exp014_leading_cone.py"
    src = p.read_text()
    assert "N_STARTS = 2500" in src, "exp014 no longer sets N_STARTS; update this mutation"
    p.write_text(src.replace("N_STARTS_QUICK = 900", "N_STARTS_QUICK = 60", 1))


def m_c4_leading_cone(d: Path) -> None:
    """Overwrite the baked output that carries the paper's only positive result.  An
    adversarial reader did this and the handle reported 10 passed, 0 failed."""
    (d / "reference" / "leading_cone.txt").write_text(
        "THE LEADING CONE IS 7-DIMENSIONAL.  WORLD A.  THE CLOSURE IS FALSE.\n")


def m_c13_mistyped_target(d: Path) -> None:
    """Mistype one published target in COMPUTING_C.md.  The whole strength of that control
    is that it matches a rational function of n across several n; a typo in the table is
    exactly the thing that would silently weaken it."""
    p = d / "COMPUTING_C.md"
    src = p.read_text()
    old = "| SU(5)/SO(5) | 5 | −657/16 | −41.062500 |"
    assert old in src, "the target table changed; update this mutation"
    p.write_text(src.replace(old, "| SU(5)/SO(5) | 5 | −655/16 | −40.937500 |", 1))


def m_c14_retired_claim(d: Path) -> None:
    """Put a retired claim back on a reader-facing surface.  This is the defect that hit the
    abstract, the README, REPORT.md and LIMITS.md in succession."""
    p = d / "REPORT.md"
    src = p.read_text()
    p.write_text(src + "\n\nThe symmetric regime closes at leading order.\n")


def m_c15_dead_anchor(d: Path) -> None:
    """Point a link at a PDF anchor the built PDF does not expose -- exactly what happens when
    a section gains a \\label but no \\hypertarget."""
    p = d / "README.md"
    src = p.read_text()
    old = "paper/atlas.pdf#nameddest=sec:closure"
    assert old in src, "the README no longer links into the paper; update this mutation"
    p.write_text(src.replace(old, "paper/atlas.pdf#nameddest=sec:doesnotexist", 1))


MUTATIONS = [
    ("C2", "a published dim K_g in the baked reference is off by one", m_c2_instrument),
    ("C3", "the exact e6 plethysm multiplicity is inflated by one", m_c3_representation),
    ("C4", "a baked verdict the paper quotes is altered", m_c4_reference),
    ("C5", "a generated table is hand-edited (stale number)", m_c5_generated),
    ("C6", "a retraction row is deleted from the ledger", m_c6_ledger),
    ("C6", "the positive controls are stripped off every high-confidence claim", m_c6_ledger_hide_defect),
    ("C7", "a quotation loses its line locations in both extractions", m_c7_citation),
    ("C7", "an uncited source is added to the bibliography", m_c7_uncited_source),
    ("C7", "a displayed quotation carries an id the fixture never heard of", m_c7_untagged_quote),
    ("C7", "a verified id is kept but the sentence under it is swapped for an invention", m_c7_swapped_body),
    ("C8", "the freeze on reference/ is disabled", m_c8_unfreeze),
    ("C9", "the paper names a file that does not exist", m_c9_missing_path),
    ("C9", "an unaccounted-for script is dropped into scripts/", m_c9_stray_script),
    ("C10", "the multiplicity layer is floored so it cannot return null", m_c10_break_null),
    ("C10", "the structural gates are loosened until noise passes", m_c10_break_gate),
    ("C11", "a count stated in the README drifts from the data", m_c11_stale_number),
    ("C12", "the cone solver is starved back to the budget where it undercounted", m_c12_break_exact_count),
    ("C4", "the baked output carrying the only positive result is overwritten", m_c4_leading_cone),
    ("C13", "a published second-order target in COMPUTING_C.md is mistyped", m_c13_mistyped_target),
    ("C14", "a retired claim is put back on a reader-facing surface", m_c14_retired_claim),
    ("C15", "a link points at a PDF anchor that does not exist", m_c15_dead_anchor),
]

IGNORE = shutil.ignore_patterns("out", "_cache", "__pycache__", "*.pyc", "sources/pdf")


def run_handle(d: Path, only: str) -> dict[str, str]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    p = subprocess.run([sys.executable, "checks/check_all.py", f"--only={only}"],
                       cwd=d, capture_output=True, text=True, env=env)
    states = {}
    for line in (p.stdout + p.stderr).splitlines():
        m = re.match(r"\[\s*(ok|FAIL|skip)\s*\]\s+(C\d+)", line)
        if m:
            states[m.group(2)] = m.group(1)
    return states


def main() -> int:
    # baseline: on the untouched artifact the selected checks must PASS, or the
    # falsification is meaningless (a check that always fails is not a check either)
    print("falsifying the checker -- every check must fail on its own violation\n")
    bad = []
    for cid, what, mutate in MUTATIONS:
        with tempfile.TemporaryDirectory(prefix="atlas-falsify-") as tmp:
            d = Path(tmp) / "artifact"
            shutil.copytree(ROOT, d, ignore=IGNORE, symlinks=True)
            base = run_handle(d, cid)
            if base.get(cid) != "ok":
                print(f"[ SETUP ] {cid}  baseline is not passing ({base.get(cid)}) -- "
                      f"cannot falsify: {what}")
                bad.append((cid, what, "baseline not passing"))
                continue
            mutate(d)
            after = run_handle(d, cid)
            fired = after.get(cid) == "FAIL"
            print(f"[{'  ok  ' if fired else ' MISS '}] {cid}  {what}"
                  + ("" if fired else f"   <-- check still reports {after.get(cid)}"))
            if not fired:
                bad.append((cid, what, f"still {after.get(cid)}"))
    print()
    if bad:
        print(f"{len(bad)} of {len(MUTATIONS)} mutations were NOT caught:")
        for cid, what, why in bad:
            print(f"    {cid}  {what}  ({why})")
        return 1
    print(f"all {len(MUTATIONS)} planted violations were caught by the check that owns them")
    return 0


if __name__ == "__main__":
    sys.exit(main())
