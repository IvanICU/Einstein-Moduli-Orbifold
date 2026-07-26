"""The handle.  One command, no network, no GPU, no database, no credentials.

Every check here can fail, and `checks/falsify.py` proves it by planting a violation of
each one and confirming it fires.  A suite that has never failed is decoration.

Checks, in the order a reader should care about them:

  C1  environment            NumPy/SciPy import; report the difference from the pinned
                             environment rather than hiding it
  C2  instrument (live)      re-derive a spanning subset of the atlas -- real type, the
                             vanishing case, Hermitian-vanishing, Hermitian-non-vanishing
                             -- and assert against the baked reference row by row
  C3  representation theory  re-run the Kostant order table and the leading-cone sweep
  C4  reference integrity    the baked outputs still contain the verdicts the paper quotes
  C5  generated tables       regenerate every paper table from the ledger; fail on drift
  C6  ledger invariants      the counts the paper asserts, including its own disclosed gap
  C7  citations              structural check always; against the PDFs when present
  C8  frozen reference       writing into reference/ must raise
  C9  documentation drift    every path named in prose exists; every script is accounted for
  C10 null response          the instrument returns null on noise, and the four structural
                             gates reject both noise and a near-miss involution
  C11 prose numbers          every number written into README.md is asserted against the
                             thing it describes
  C12 re-execute             every fast script is RUN, not grepped, and must exit 0;
                             each asserts its own closed forms internally
  C13 the c protocol         the published second-order targets quoted in
                             COMPUTING_C.md, recomputed from their closed forms
  C14 retired claims         no reader-facing surface still carries a claim the work
                             has withdrawn -- the defect that hit four surfaces in a row
  C15 links                  every markdown link resolves, and every PDF anchor is a
                             destination the built PDF actually exposes

Usage:  python3 checks/check_all.py [--full] [--only C2,C5]
        --full  re-derives all 12 atlas rows instead of the spanning 4, and runs the
                two slow reference scripts.  Measured: ~1700 CPU-seconds for the atlas
                sweep alone (it is BLAS-parallel, so ~100-320 s wall depending on load).
"""
from __future__ import annotations

import contextlib
import csv
import io
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

FULL = "--full" in sys.argv
ONLY = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--only=")), None)

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"
results: list[tuple[str, str, str]] = []


def record(cid: str, ok: bool | None, msg: str) -> None:
    state = SKIP if ok is None else (PASS if ok else FAIL)
    results.append((cid, state, msg))
    mark = {PASS: "  ok  ", FAIL: " FAIL ", SKIP: " skip "}[state]
    print(f"[{mark}] {cid}  {msg}")


def wanted(cid: str) -> bool:
    return ONLY is None or cid in ONLY


# --------------------------------------------------------------------------- C1
def c1_environment() -> None:
    try:
        import numpy
        import scipy
    except Exception as exc:                                    # pragma: no cover
        record("C1", False, f"NumPy/SciPy not importable: {exc}")
        return
    here = (f"python {sys.version.split()[0]} numpy {numpy.__version__} "
            f"scipy {scipy.__version__}")
    ref = (ROOT / "reference" / "ENVIRONMENT.txt")
    pinned = ref.read_text().splitlines()[0] if ref.exists() else "(no reference)"
    same = here == pinned
    record("C1", True, f"running: {here}"
                       + ("  (identical to the pinned environment)" if same
                          else f"\n         pinned:  {pinned}\n"
                               f"         DIFFERENT -- numbers below are what YOUR "
                               f"environment produces, and C2/C4 compare them to the pinned run"))


# --------------------------------------------------------------------------- C2
SPANNING = [
    ("SU(3)/SO(3)", "real type, non-vanishing"),
    ("SU(4)/Sp(2) ≅ S⁵", "real type, vanishing"),
    ("CP² = Gr₁(C³)", "Hermitian, vanishing -- the row that falsified the first instrument"),
    ("Gr₂(C⁴)", "Hermitian, non-vanishing"),
]


def _reference_rows() -> dict[str, dict]:
    sys.path.insert(0, str(ROOT / "checks"))
    from render_paper_data import parse_ied
    rows, _ok, _tot = parse_ied()
    return {r["space"]: r for r in rows}


def c2_instrument() -> None:
    try:
        import run_ied_full as rf
    except Exception as exc:
        record("C2", False, f"cannot import the instrument: {exc}")
        return
    ref = _reference_rows()
    todo = rf.SPACES if FULL else [s for s in rf.SPACES
                                   if s[0] in {n for n, _ in SPANNING}]
    # be explicit that the default covers 4 of 12 rows: an adversarial reader changed a
    # published value in one of the other eight and the default run stayed green.
    if not FULL and len(todo) != len(SPANNING):
        record("C2", False, f"spanning set names {len(SPANNING)} spaces but matched "
                            f"{len(todo)} in the instrument -- the labels drifted")
        return
    bad, t0 = [], time.time()
    for label, n, typ, k, pub in todo:
        with contextlib.redirect_stdout(io.StringIO()):
            r = rf.run_one(label, n, typ, k, pub)
        if r["dim_Kg"] != pub:
            bad.append(f"{label}: computed {r['dim_Kg']} vs published {pub}")
        rr = ref.get(label)
        if rr is None:
            bad.append(f"{label}: no such row in the baked reference")
        elif (str(r["dim_Kg"]) != rr["computed"] or str(r["mult"]) != rr["mult"]
              or str(r["m_S20"]) != rr["mS20"] or str(r["m_Om1"]) != rr["mOm1"]):
            bad.append(f"{label}: live ({r['m_S20']},{r['m_Om1']},{r['mult']},{r['dim_Kg']}) "
                       f"!= reference ({rr['mS20']},{rr['mOm1']},{rr['mult']},{rr['computed']})")
    dt = time.time() - t0
    record("C2", not bad,
           f"{len(todo)} space(s) re-derived live in {dt:.1f}s and matched the published "
           f"values and the baked reference" if not bad else "; ".join(bad))


# --------------------------------------------------------------------------- C3
def _run_script(name: str) -> tuple[int, str]:
    p = subprocess.run([sys.executable, name], cwd=ROOT / "scripts",
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def c3_representation_theory() -> None:
    problems = []
    rc, out = _run_script("exp012_kostant_obstruction_order.py")
    if rc != 0:
        problems.append(f"exp012 exit {rc}")
    m = re.search(r"(\d+) simple algebras checked, (\d+) failures", out)
    if not m:
        problems.append("exp012 printed no control line")
    else:
        n_alg, n_fail = int(m.group(1)), int(m.group(2))
        if n_fail != 0:
            problems.append(f"exp012: {n_fail} degree-table control failures")
        if n_alg < 31:
            problems.append(f"exp012 covered {n_alg} algebras, expected at least 31")
    if "E_6" not in out:
        problems.append("exp012 output does not mention E_6, the case section 4 turns on")
    rc, out8 = _run_script("exp008_e6_multiplicity.py")
    if rc != 0:
        problems.append(f"exp008 exit {rc}")
    if "dim Hom_{E₆}(S³𝔢₆, 𝔢₆) = 1" not in out8:
        problems.append("exp008 no longer reports dim Hom(S^3 e6, e6) = 1")
    if "ALL CONTROLS PASSED" not in out8:
        problems.append("exp008 controls did not pass")
    record("C3", not problems,
           "Kostant degree table (31 algebras, 0 control failures) and the exact e6 "
           "plethysm dim Hom(S^3 e6, e6) = 1 both re-derived"
           if not problems else "; ".join(problems))


# --------------------------------------------------------------------------- C4
# All TEN baked outputs, each with needles that carry content rather than mood.
#
# WHY ALL TEN.  An adversarial reader overwrote reference/leading_cone.txt with the
# sentence "THE LEADING CONE IS 7-DIMENSIONAL.  THE CLOSURE IS FALSE." and the handle
# reported 10 passed, 0 failed -- because four of the ten baked outputs, including the one
# carrying the only positive result in the paper, were neither re-run nor grepped nor
# parsed.  Quality tracked the checked perimeter exactly: every defect that reader found
# was outside it.  So the perimeter now contains every file.
REFERENCE_VERDICTS = {
    "ied_atlas_12.txt": ["AGREEMENT WITH PUBLISHED VALUES: 12/12"],
    "e6f4_entry_control.txt": ["computed dim K_g = 78", "ENTRY CONTROL PASSED"],
    "kostant_orders_31.txt": ["31 simple algebras checked, 0 failures"],
    "e6_multiplicities.txt": ["dim Hom_{E₆}(S³𝔢₆, 𝔢₆) = 1", "ALL CONTROLS PASSED"],
    # NB the phrase "positive control" is the author's reading of these two lines, not a
    # string the script prints.  The needles are the two arms themselves.
    "product_Rcirc_discriminator.txt": ["Rcirc(h_mixed) identically zero? True",
                                        "nonzero diag entries): 1 1"],
    "vakil_signature.txt": ["WHAT THIS DOES NOT SHOW"],
    # the four that were outside the perimeter
    "leading_cone.txt": ["EXP-014: every ray count matches its closed form",
                         "THE D_4 PROBE FIRES", "        8     70     70",
                         "        1.000  -3.000   3.0000     80     80"],
    "five_families_one_scalar.txt": ["c_4 : NOT COMPUTED", "Five scalars"],
    # the needles are the two halves that matter: the disagreement, and the METHOD
    # control showing the same machinery reproduces the survey where the survey is right
    "case2_pair_not_scalar.txt": ["Q is V x V, not the diagonal image",
                                  "reproduces the survey where the survey is right"],
    "finite_quotient_nonequidim.txt": ["finite quotient preserves the 2-vs-1 dimension spread",
                                       "A.SLICEISDEBT"],
    "vakil_primary_level.txt": ["NON-equidimensional, spread = 2-1 = 1 in complex dim"],
}


def c4_reference_integrity() -> None:
    missing = []
    for name, needles in REFERENCE_VERDICTS.items():
        p = ROOT / "reference" / name
        if not p.exists():
            missing.append(f"{name}: absent")
            continue
        text = p.read_text()
        for needle in needles:
            if needle not in text:
                missing.append(f"{name}: does not contain {needle!r}")
    record("C4", not missing,
           f"{len(REFERENCE_VERDICTS)} baked outputs still carry the verdicts the paper "
           f"quotes" if not missing else "; ".join(missing))


# --------------------------------------------------------------------------- C5
def c5_generated_tables() -> None:
    p = subprocess.run([sys.executable, "checks/render_paper_data.py", "--check"],
                       cwd=ROOT, capture_output=True, text=True)
    record("C5", p.returncode == 0,
           "every table and macro in the paper regenerates byte-identically from the "
           "ledger and the reference outputs"
           if p.returncode == 0 else p.stdout.strip() or p.stderr.strip())


# --------------------------------------------------------------------------- C6
def _csv(name: str) -> list[dict]:
    with (ROOT / "ledger" / name).open(newline="") as fh:
        return list(csv.DictReader(fh))


LEDGER_EXPECT = {
    "claims": 281, "live": 187, "open": 48, "retracted": 22, "downgraded": 16,
    "superseded": 8, "controls": 322, "gates": 29, "retraction_records": 15,
    "retracted_without_record": 10, "records_without_retracted_claim": 3,
    "live_high_confidence": 152, "live_high_confidence_without_positive_control": 0,
}


def c6_ledger() -> None:
    claims, controls = _csv("ledger_claim.csv"), _csv("ledger_control.csv")
    gates, retr = _csv("ledger_gate.csv"), _csv("ledger_retraction.csv")
    st = Counter(c["status"] for c in claims)
    r_ids = {r["claim_id"] for r in retr}
    c_ids = {c["id"] for c in claims if c["status"] == "retracted"}
    got = {
        "claims": len(claims), "live": st["live"], "open": st["open"],
        "retracted": st["retracted"], "downgraded": st["downgraded"],
        "superseded": st["superseded"], "controls": len(controls),
        "gates": len(gates), "retraction_records": len(retr),
        "retracted_without_record": len(c_ids - r_ids),
        "records_without_retracted_claim": len(r_ids - c_ids),
    }
    diff = {k: (v, LEDGER_EXPECT[k]) for k, v in got.items() if v != LEDGER_EXPECT[k]}
    by_claim = Counter(c["claim_id"] for c in controls
                       if c["kind"] == "positive" and c["result"] == "pass")
    live7 = [c["id"] for c in claims
             if c["status"] == "live" and int(c["d_level"] or 0) >= 7]
    got["live_high_confidence"] = len(live7)
    got["live_high_confidence_without_positive_control"] = sum(
        1 for cid in live7 if by_claim[cid] == 0)
    diff = {k: (v, LEDGER_EXPECT[k]) for k, v in got.items() if v != LEDGER_EXPECT[k]}
    record("C6", not diff,
           f"ledger counts as asserted ({got['claims']} claims; {got['retracted']} "
           f"retracted, {got['retracted_without_record']} of them with no recorded reason; "
           f"all {got['live_high_confidence']} live high-confidence claims carry a passing "
           f"positive control)"
           if not diff else f"{diff}")


# --------------------------------------------------------------------------- C7
def c7_citations() -> None:
    doc = json.loads((ROOT / "sources" / "citations.json").read_text())
    problems = []
    # the paper is atlas.tex PLUS everything it \input{}s -- a citation moved into a
    # generated table is still in the paper, and scanning only the top-level file was how
    # this check first reported two perfectly good citations as orphans
    tex = (ROOT / "paper" / "atlas.tex").read_text() + "".join(
        f.read_text() for f in sorted((ROOT / "paper" / "generated").glob("*.tex")))
    for c in doc["citations"]:
        if c["line_plain"] is None and c["line_layout"] is None:
            problems.append(f"{c['id']}: unresolved in both extractions")
        if c["source"] not in doc["sources"]:
            problems.append(f"{c['id']}: cites unknown source {c['source']}")
    for key in doc["sources"]:
        if f"\\cite{{{key}}}" not in tex and f"\\bibitem{{{key}}}" not in tex:
            # bibliography is \input, so only \cite can appear in atlas.tex
            if f"\\cite{{{key}}}" not in tex:
                problems.append(f"source {key} is shipped but never cited in the paper")
    # Source quotations in the paper are tagged \\begin{sourcequote}{Q.ID}, so this is an
    # exact check rather than a fuzzy text match: every displayed id must exist in the
    # fixture, and every fixture entry must be displayed or cited somewhere.
    # id AND body.  An adversarial reader replaced the text of Q.THM613 with an invented
    # sentence -- "Every Einstein moduli germ in every dimension is an orbifold, as the
    # present author has shown." -- left the verified id in place, and C7 said ok, because
    # it only ever matched identifiers.  A citation check that does not read the quotation
    # is an attribution laundering machine.
    body_pat = re.compile(
        r"\\begin\{sourcequote\}\{([A-Z0-9._]+)\}(.*?)\\end\{sourcequote\}", re.S)
    by_id = {c["id"]: c["quote"] for c in doc["citations"]}

    # macros that stand for WORDS in the quoted text.  Stripping every command blindly
    # deletes "dim" and "Isom" and then reports a mismatch the author would "fix" by
    # weakening the check -- so expand these first, and strip the rest.
    WORD_MACROS = {r"\\Isom": "isom", r"\\Def": "def", r"\\Hom": "hom",
                   r"\\dim": "dim", r"\\gfrak": "g", r"\\pfrak": "p",
                   r"\\hfrak": "h", r"\\eps": "varepsilon", r"\\Emod": "e"}

    def normalise(s: str) -> str:
        """Reduce both sides to a bare word sequence.

        The fixture holds raw pdftotext output ("If dim M = 4, any K"); the paper types the
        same sentence as LaTeX ("If $\\dim M=4$, any K\\"ahler").  Comparing them means
        expanding the word-valued macros, throwing away every other command, brace and
        accent, and keeping the words -- which is the right strictness, because it is the
        WORDS that are the citation.
        """
        for m, w in WORD_MACROS.items():
            s = re.sub(m + r"(?![A-Za-z])", " " + w + " ", s)
        s = re.sub(r"\\[A-Za-z]+", " ", s)          # every remaining LaTeX command
        s = re.sub(r"[^0-9A-Za-z.]+", " ", s)        # keep digits, letters, the 6.13 dot
        return " ".join(s.split()).lower()

    for cid, body in body_pat.findall(tex):
        if cid not in by_id:
            continue
        shown, want = normalise(body), normalise(by_id[cid])
        # the fixture stores one line; the paper may display a little more around it, so
        # require the fixture's words to be a contiguous run inside what is displayed
        if want not in shown:
            problems.append(f"{cid}: the text displayed in the paper is not the quotation "
                            f"in the fixture. fixture: {by_id[cid][:60]!r}; shown: "
                            f"{body.strip()[:60]!r}")

    displayed = set(re.findall(r"\\begin\{sourcequote\}\{([A-Z0-9._]+)\}", tex))
    known = {c["id"] for c in doc["citations"]}
    for cid in sorted(displayed - known):
        problems.append(f"the paper displays quotation {cid}, which is not in the fixture")
    for cid in sorted(known - displayed):
        if f"\\qref{{{cid}}}" not in tex:
            problems.append(f"fixture entry {cid} is neither displayed nor referenced "
                            f"in the paper")
    if not displayed:
        problems.append("no tagged source quotations found -- the check has nothing to do")
    pdf_dir = ROOT / "sources" / "pdf"
    online = "not run (sources/pdf/ is empty -- run sources/fetch_sources.sh for the "
    if any(pdf_dir.glob("*.pdf")) if pdf_dir.exists() else False:
        rc = subprocess.run([sys.executable, "checks/check_citations_online.py"],
                            cwd=ROOT, capture_output=True, text=True)
        online = ("PDFs verified: " + rc.stdout.strip().splitlines()[-1]
                  if rc.returncode == 0 else f"PDF check FAILED: {rc.stdout}{rc.stderr}")
        if rc.returncode != 0:
            problems.append(online)
    else:
        online += "provenance half of this check)"
    record("C7", not problems,
           f"{len(doc['citations'])} quotations structurally consistent with the paper; "
           f"{online}" if not problems else "; ".join(problems))


# --------------------------------------------------------------------------- C8
def c8_frozen_reference() -> None:
    import artifact_paths as ap
    try:
        ap.writable(ap.REFERENCE / "ied_atlas_12.txt")
    except ap.FrozenReference:
        try:
            p = ap.local_out("ied_atlas_12.txt")
        except Exception as exc:
            record("C8", False, f"reference is frozen but local_out() broke: {exc}")
            return
        ok = p.parent.name == "out" and ".LOCAL." in p.name
        record("C8", ok, "writing into reference/ raises, and a reader's run is redirected "
                         f"to {p.relative_to(ROOT)}" if ok
                         else f"redirect went to the wrong place: {p}")
        return
    record("C8", False, "reference/ is WRITABLE -- a reader's run can destroy the "
                        "published numbers")


# --------------------------------------------------------------------------- C9
def c9_doc_drift() -> None:
    problems = []
    texts = {p: p.read_text(errors="replace")
             for p in [ROOT / "README.md", ROOT / "LIMITS.md", ROOT / "COMPUTING_C.md",
                       ROOT / "paper" / "atlas.tex"]
             if p.exists()}
    # every artifact-relative path mentioned in prose must exist
    pat = re.compile(r"(?:paper|scripts|checks|reference|ledger|sources)"
                     r"/[A-Za-z0-9_\\-]+(?:\.[A-Za-z0-9]+)?(?:/[A-Za-z0-9_\\.-]+)?")
    named = set()
    for p, t in texts.items():
        for m in pat.finditer(t):
            named.add(m.group(0).replace("\\_", "_").rstrip("/.,"))
    for rel in sorted(named):
        if "*" in rel or rel.endswith("/"):
            continue
        if not (ROOT / rel).exists():
            problems.append(f"named but absent: {rel}")
    # every script must be either run by the reference bake or imported by one that is
    sys.path.insert(0, str(ROOT / "checks"))
    from bake_reference import JOBS
    baked = {j[1] for j in JOBS}
    libs = {"symspace.py", "ied_casimir.py", "hom_fast.py", "artifact_paths.py",
            "e6_algebra.py", "e6_compact.py", "run_ied_full.py"}
    for s in sorted((ROOT / "scripts").glob("*.py")):
        if s.name not in baked and s.name not in libs:
            problems.append(f"scripts/{s.name} is shipped but neither baked nor a library")
    if (ROOT / "MANIFEST.json").exists():
        man = json.loads((ROOT / "MANIFEST.json").read_text())
        n_scripts = len(list((ROOT / "scripts").glob("*.py")))
        if man.get("counts", {}).get("scripts") != n_scripts:
            problems.append(f"MANIFEST says {man.get('counts', {}).get('scripts')} scripts, "
                            f"found {n_scripts}")
    else:
        problems.append("MANIFEST.json absent")
    record("C9", not problems,
           f"{len(named)} paths named in prose all exist; every shipped script is baked or "
           f"a declared library; MANIFEST counts match"
           if not problems else "; ".join(problems))


# --------------------------------------------------------------------------- C10
def c10_null_response() -> None:
    p = subprocess.run([sys.executable, "checks/null_test.py"], cwd=ROOT,
                       capture_output=True, text=True)
    tail = (p.stdout + p.stderr).strip().splitlines()
    record("C10", p.returncode == 0,
           tail[-1] if tail else "no output"
           if p.returncode == 0 else " | ".join(tail[-4:]))



# --------------------------------------------------------------------------- C11
# Numbers written into PROSE, asserted against the thing they describe.
#
# This check exists because a cold reader found four of them stale at once -- "nine
# checks" in a tool whose C9 exists to catch documentation drift, "~1 min" for a 4-second
# run, "five defects" over a seven-row table, "14 quotations" after two more were added.
# Every one was in the prose ABOUT the checks, which is the one place the checks were not
# looking.  Each entry below is (file, regex with one capture group, a callable returning
# the true value).  Add a number to the prose, add a row here, or it will rot.
def _n_pdf_pages() -> int:
    out = subprocess.run(["pdfinfo", str(ROOT / "paper" / "atlas.pdf")],
                         capture_output=True, text=True)
    if out.returncode != 0:
        return -1
    return int(re.search(r"Pages:\s+(\d+)", out.stdout).group(1))


def _limits_defect_rows() -> int:
    rows, seen_header = 0, False
    for line in (ROOT / "LIMITS.md").read_text().splitlines():
        if line.startswith("| # | defect | status |"):
            seen_header = True
            continue
        if seen_header:
            if not line.startswith("|"):
                break
            if not set(line) <= set("|- "):
                rows += 1
    return rows


def c11_prose_numbers() -> None:
    import json as _json
    doc = _json.loads((ROOT / "sources" / "citations.json").read_text())
    man = _json.loads((ROOT / "MANIFEST.json").read_text())
    claims = _csv("ledger_claim.csv")
    st = Counter(c["status"] for c in claims)
    sys.path.insert(0, str(ROOT / "checks"))
    from render_paper_data import parse_ied
    ied_rows, ied_ok, ied_tot = parse_ied()
    pairs = sum(1 for c in doc["citations"] for m in ("plain", "layout")
                if c.get(f"line_{m}"))
    n_scripts = len(list((ROOT / "scripts").glob("*.py")))

    facts = [
        ("README.md", r"\*\*\[`paper/atlas\.pdf`\]\(paper/atlas\.pdf\)\*\* — (\d+) pages",
         _n_pdf_pages, "page count of the built PDF"),
        ("README.md", r"`\./verify\.sh`\s*# (\d+) checks|# (\d+) checks, ~",
         lambda: len(CHECKS), "number of checks"),
        ("README.md", r"machine-checked, (\d+)/\d+ vs published",
         lambda: ied_ok, "instrument agreements"),
        ("README.md", r"machine-checked, \d+/(\d+) vs published",
         lambda: ied_tot, "instrument cases"),
        ("README.md", r"\*\*the ledger\*\*: (\d+) claims", lambda: len(claims), "claims"),
        ("README.md", r"(\d+) claims, \d+ retracted", lambda: len(claims), "claims"),
        ("README.md", r"\d+ claims, (\d+) retracted", lambda: st["retracted"], "retracted"),
        ("README.md", r"`scripts/` holds the (\d+) computations", lambda: n_scripts, "scripts"),
        ("README.md", r"surfaced (\w+) defects", lambda: _limits_defect_rows(),
         "defects listed in LIMITS section 1"),
        ("README.md", r"The (\w+) primary PDFs are \*\*not redistributed",
         lambda: len(doc["sources"]), "primary sources"),
        ("README.md", r"re-locates all (\d+) quote/line pairs", lambda: pairs, "quote/line pairs"),
        ("README.md", r"its (\d+) markdown files of self-correction",
         lambda: man["source"]["tracked_markdown_files"], "source markdown files"),
        ("LIMITS.md", r"It has (\w+) parts", lambda: len(re.findall(
            r"^## §\d", (ROOT / "LIMITS.md").read_text(), re.M)),
         "number of parts LIMITS.md announces"),
        ("LIMITS.md", r"verified 5 hashes and (\d+) quote/line pairs",
         lambda: pairs, "quote/line pairs"),
        ("LIMITS.md", r"\*\*(\d+) of the 22 retracted claims carry no retraction record\*\*",
         lambda: len({c["id"] for c in claims if c["status"] == "retracted"}
                     - {r["claim_id"] for r in _csv("ledger_retraction.csv")}),
         "retracted claims with no record"),
    ]
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
             "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}
    problems, checked = [], 0
    for fname, pattern, truth, what in facts:
        if not what:
            continue
        text = (ROOT / fname).read_text()
        m = re.search(pattern, text)
        if m is None:
            problems.append(f"{fname}: the sentence stating {what} is gone -- either the "
                            f"prose changed or this check is stale")
            continue
        raw = next(g for g in m.groups() if g)
        got = words.get(raw.lower(), None)
        if got is None:
            got = int(raw)
        want = truth()
        checked += 1
        if got != want:
            problems.append(f"{fname}: says {raw} for {what}; it is {want}")
    record("C11", not problems,
           f"{checked} numbers stated in prose all match what they describe"
           if not problems else "; ".join(problems))



# --------------------------------------------------------------------------- C12
# Re-EXECUTE, not grep.  Every script that finishes in seconds is run here and required to
# exit 0; each one now carries its own exact assertions internally, so a wrong answer is a
# non-zero exit rather than a line of prose a grep might still match.
#
# exp014 is the important one: it carries the only positive result in the paper, its solver
# is random multistart least-squares -- a machine that cannot prove a cone empty -- and at
# the multistart budget it originally shipped it returned 69 rays where the closed form
# gives C(8,4) = 70, 79 where 2^3*C(5,3) = 80, and 30 where 2^5 = 32, printing `ok` on all
# three because its ok flag never looked at the ray count.  It now asserts the closed forms.
FAST_SCRIPTS = [
    ("exp014_leading_cone.py", ["--quick"],
     "the leading obstruction cone, with every ray count asserted against a closed form"),
    ("exp013_five_spaces_one_scalar.py", [], "the five families and the scalar each reduces to"),
    ("exp020_survey_error_case2.py", [], "case (2) carries a PAIR, not a scalar"),
    ("exp027_vakil_signature.py", [], "nonzero signature for ample A"),
    ("exp062_finite_quotient_nonequidim.py", [], "a finite quotient keeps non-equidimensionality"),
    ("exp073_product_Rcirc_discriminator.py", [], "holomorphic Sym^2 sections are not Einstein"),
    ("exp074_vakil_primary_level.py", [], "Vakil's germ is primary-level"),
]


def c12_rerun_fast_scripts() -> None:
    problems, t0 = [], time.time()
    for name, args, what in FAST_SCRIPTS:
        p = subprocess.run([sys.executable, name] + args, cwd=ROOT / "scripts",
                           capture_output=True, text=True)
        if p.returncode != 0:
            tail = (p.stdout + p.stderr).strip().splitlines()[-3:]
            problems.append(f"{name} exit {p.returncode}: {' | '.join(tail)}")
    record("C12", not problems,
           f"{len(FAST_SCRIPTS)} scripts re-executed in {time.time() - t0:.0f}s, all exit 0 "
           f"(each asserts its own closed forms internally)"
           if not problems else "; ".join(problems))


# --------------------------------------------------------------------------- C13
def c13_c_protocol() -> None:
    r = subprocess.run([sys.executable, "checks/check_c_protocol.py"], cwd=ROOT,
                       capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()
    record("C13", r.returncode == 0,
           tail[-1] if tail else "no output" if r.returncode == 0
           else " | ".join(tail[-4:]))


# --------------------------------------------------------------------------- C14
# Each entry: the retired phrasing, and why it was retired.  A hit is a surface that still
# carries a claim the work has withdrawn.
RETIRED_PHRASINGS = [
    ("cannot be worse than an orbifold at that order",
     "a leading cone that is a ray does NOT settle the actual germ"),
    ("tameness is not a consequence of equivariance",
     "two orbits is still a line; only the one-orbit COUNT is unforced"),
    ("this tameness is not structural",
     "same overclaim, earlier wording"),
    ("symmetric regime closes",
     "the leading-order result does not close the regime"),
    ("four of the ten recorded steps are sketches",
     "the count moved to 9 entries with 3 sketches and 1 gap"),
    ("four steps marked as sketches", "same stale count"),
    ("Z/\\pm", "the germ is Z; the +- was a spurious quotient"),
    ("Z/±", "the germ is Z; the +- was a spurious quotient"),
    ("across-branch injectivity", "dissolved once the spurious +- was removed"),
    ("first non-vanishing order",
     "ambiguous: 'admissible' and 'realised' are different indices (Definition 6.1)"),
    ("Teichm\u00fcller space — a smooth ball",
     "elides the quotient by isotopy-trivial diffeomorphisms"),
    ("moduli space is unobstructed (Bogomolov",
     "BTT is about complex-structure deformations, not Einstein moduli"),
]
# Surfaces a reader meets.  The paper is included: its abstract was the first to drift.
CLAIM_SURFACES = ["README.md", "REPORT.md", "RESULTS.md", "ATLAS.md", "LIMITS.md",
                  "COMPUTING_C.md", "SEAL.md", "paper/atlas.tex"]

# Places that quote a retired wording ON PURPOSE, to record what was withdrawn.  This is an
# explicit list rather than a keyword heuristic: a heuristic produces false positives, false
# positives get the check loosened, and a loosened check is how a check dies.  Each entry is
# (file, phrase, why it is allowed there).
HISTORICAL_MENTIONS = [
    ("SEAL.md", "Z/±", "the provenance list quotes the commit message that fixed it"),
    ("paper/atlas.tex", "Z/\\pm",
     "Remark 1.1 states the corrected claim by quoting the wrong one"),
    ("paper/atlas.tex", "across-branch injectivity",
     "two passages explain what happened to that step; naming it is the point"),
    ("LIMITS.md", "across-branch injectivity",
     "section 7 records the referee finding that dissolved it"),
    ("LIMITS.md", "cannot be worse than an orbifold at that order",
     "section 7 quotes the retired abstract sentence"),
    ("LIMITS.md", "tameness is not a consequence of equivariance",
     "section 7 quotes the retired claim"),
    ("LIMITS.md", "first non-vanishing order", "section 7 records the ambiguity"),
    ("LIMITS.md", "four of the ten recorded steps are sketches",
     "section 7 records the count that moved"),
    ("LIMITS.md", "Z/±", "section 7 records the corrected germ"),
    ("LIMITS.md", "symmetric regime closes", "section 7 records the retired title"),
]


def c14_retired_claims() -> None:
    problems = []
    for fname in CLAIM_SURFACES:
        f = ROOT / fname
        if not f.exists():
            problems.append(f"{fname}: absent")
            continue
        text = f.read_text(errors="replace")
        for phrase, why in RETIRED_PHRASINGS:
            for i, line in enumerate(text.splitlines(), 1):
                if phrase in line:
                    # LIMITS.md and the paper quote retired wordings ON PURPOSE, to record
                    # what was withdrawn.  Those lines say so; a bare restatement does not.
                    if any(f == fname and ph == phrase
                           for f, ph, _ in HISTORICAL_MENTIONS):
                        continue
                    problems.append(f"{fname}:{i} still says {phrase!r} -- {why}")
    record("C14", not problems,
           f"none of the {len(RETIRED_PHRASINGS)} retired phrasings appears on any of the "
           f"{len(CLAIM_SURFACES)} reader-facing surfaces"
           if not problems else "; ".join(problems[:6]))


# --------------------------------------------------------------------------- C15
def c15_links() -> None:
    r = subprocess.run([sys.executable, "checks/check_links.py"], cwd=ROOT,
                       capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()
    record("C15", r.returncode == 0,
           tail[-1] if tail and r.returncode == 0 else " | ".join(tail[-4:]))


CHECKS = [("C1", c1_environment), ("C2", c2_instrument), ("C3", c3_representation_theory),
          ("C4", c4_reference_integrity), ("C5", c5_generated_tables), ("C6", c6_ledger),
          ("C7", c7_citations), ("C8", c8_frozen_reference), ("C9", c9_doc_drift),
          ("C10", c10_null_response), ("C11", c11_prose_numbers),
          ("C12", c12_rerun_fast_scripts),
          ("C13", c13_c_protocol), ("C14", c14_retired_claims), ("C15", c15_links)]


def main() -> int:
    t0 = time.time()
    print(f"obstruction-atlas handle   loadavg {os.getloadavg()[0]:.2f}   "
          f"{'full' if FULL else 'spanning'} mode\n")
    for cid, fn in CHECKS:
        if not wanted(cid):
            record(cid, None, "not selected")
            continue
        try:
            fn()
        except Exception as exc:
            record(cid, False, f"raised {type(exc).__name__}: {exc}")
    n_fail = sum(1 for _, s, _ in results if s == FAIL)
    print(f"\n{len(results) - n_fail - sum(1 for _, s, _ in results if s == SKIP)} passed, "
          f"{n_fail} failed, {sum(1 for _, s, _ in results if s == SKIP)} skipped "
          f"in {time.time() - t0:.1f}s wall")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
