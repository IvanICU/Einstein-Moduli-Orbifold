"""Check the published targets quoted in COMPUTING_C.md against their closed forms.

WHY.  `COMPUTING_C.md` hands the next person the protocol for computing `c` -- the one
number the atlas's most dangerous cell reduces to and does not decide.  The strongest thing
in that protocol is the positive control at second order: Hall-Schwahn-Semmelmann Cor. 5.14
gives Koiso's Psi as a RATIONAL FUNCTION of n, and matching a rational function across
several n is essentially impossible by accident.

That strength is worth nothing if the table of targets is mistyped.  So every row is
recomputed here from the two formulas, in exact rational arithmetic, and compared against
the document -- parsed out of the document itself, not restated here.  A typo in the table,
or a formula edited without the table, fails.

    SU(n)/SO(n):   -(n+4)(7n^2 + 4n + 24) / [8(n+1)]
    SU(2n)/Sp(n):  -(n-2)(7n^2 - 2n + 6)  / (2n-1)

Usage:  python3 checks/check_c_protocol.py
"""
from __future__ import annotations

import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "COMPUTING_C.md"


def psi_so(n: int) -> Fraction:
    return Fraction(-(n + 4) * (7 * n * n + 4 * n + 24), 8 * (n + 1))


def psi_sp(n: int) -> Fraction:
    return Fraction(-(n - 2) * (7 * n * n - 2 * n + 6), 2 * n - 1)


ROW = re.compile(
    r"^\|\s*SU\((\d+)\)/(SO|Sp)\((\d+)\)\s*\|\s*(\d+)\s*\|\s*\*{0,2}(-?−?[\d/]+)\*{0,2}\s*\|"
    r"\s*(-?−?[\d.]+)\s*\|", re.M)


def parse(tok: str) -> Fraction:
    tok = tok.replace("−", "-").strip()
    return Fraction(tok)


def main() -> int:
    if not DOC.exists():
        print(f"missing {DOC}", file=sys.stderr)
        return 2
    text = DOC.read_text()
    rows = ROW.findall(text)
    if not rows:
        print("no target rows parsed out of COMPUTING_C.md -- the table format changed, "
              "and an unparsed table is an unchecked table", file=sys.stderr)
        return 1

    problems = []
    for outer, fam, inner, n_str, exact_str, dec_str in rows:
        n = int(n_str)
        want = psi_so(n) if fam == "SO" else psi_sp(n)
        got = parse(exact_str)
        dec = float(parse(dec_str))
        label = f"SU({outer})/{fam}({inner}) n={n}"
        if got != want:
            problems.append(f"{label}: table says {got}, formula gives {want}")
        elif abs(float(want) - dec) > 5e-7:
            problems.append(f"{label}: decimal {dec} does not match {float(want):.6f}")
        else:
            print(f"  ok   {label:<24} {str(want):>10}  {float(want):12.6f}")

    # the free cross-check the document leans on: the sp coefficient must vanish at n = 2,
    # which is S^5, where this project's own instrument independently finds K_g = 0
    if psi_sp(2) != 0:
        problems.append("the sp(n) coefficient no longer vanishes at n = 2, so the "
                        "cross-check against K_g(S^5) = 0 that the document claims is void")

    # and the definition of c must still be a single one
    if text.count("c  :=") != 1:
        problems.append("COMPUTING_C.md no longer states exactly one operational "
                        "definition of c; the whole point of section 1 is that there is one")

    print()
    if problems:
        print(f"C PROTOCOL FAILED ({len(problems)}):")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"{len(rows)} published targets recomputed from the closed forms and matched; "
          f"the n = 2 cross-check holds; one definition of c.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
