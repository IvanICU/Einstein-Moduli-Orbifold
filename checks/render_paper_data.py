"""Render every number, table and reference in the paper FROM the sources of record.

Nothing numeric in `paper/atlas.tex` is typed by hand.  The paper \\input{}s the files
this script writes, and `checks/check_all.py` re-runs this script and fails the build if
the regenerated files differ from the committed ones.  So a stale number in the paper is
not a documentation slip that survives -- it is a failing check.

Sources of record, in the order the paper trusts them:
  reference/ied_atlas_12.txt        the instrument's own verdict table (baked output)
  reference/TIMINGS.json            measured wall/CPU/load per reference script
  ledger/ledger_*.csv               the claim ledger, exported from PostgreSQL
  ledger/atlas_*.csv                the obstruction-atlas tables, same export
  sources/citations.json            the bibliography, verified against the PDFs

Usage:  python3 checks/render_paper_data.py [--check]
        --check exits 1 if any generated file would change.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regimes import COMPUTED_HERE, REGIMES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "paper" / "generated"
REF = ROOT / "reference"
LEDGER = ROOT / "ledger"


def die(msg: str) -> None:
    print(f"render_paper_data: {msg}", file=sys.stderr)
    sys.exit(2)


def tex_escape(s: str) -> str:
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
                 ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"),
                 ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")]:
        s = s.replace(a, b)
    return s


SUP = {"\u00b2": "2", "\u00b3": "3", "\u2074": "4", "\u2075": "5", "\u2076": "6",
       "\u2077": "7", "\u2078": "8", "\u2079": "9", "\u00b9": "1"}
SUB = {"\u2080": "0", "\u2081": "1", "\u2082": "2", "\u2083": "3", "\u2084": "4",
       "\u2085": "5", "\u2086": "6"}


def latex_space(s: str) -> str:
    """A space label straight to final LaTeX maths.

    The instrument's labels use unicode super/subscripts ("CP\u00b2 = Gr\u2081(C\u00b3)").
    Escaping them and then hoping is what produces "S\\textasciicircum{}5" in a table, so
    this converts to real maths in one pass instead.  It asserts that no TeX special
    character survives, rather than silently emitting one.
    """
    out = []
    for ch in s:
        if ch in SUP:
            out.append(f"$^{{{SUP[ch]}}}$")
        elif ch in SUB:
            out.append(f"$_{{{SUB[ch]}}}$")
        elif ch == "\u2245":
            out.append("$\\cong$")
        else:
            out.append(ch)
    r = "".join(out)
    bad = set(r) & set("&%#~^\\_{}") - set("^_{}\\")
    assert not bad, f"unescaped TeX special {bad} in {s!r}"
    return r


# ---------------------------------------------------------------- IED atlas table
IED_ROW = re.compile(
    r"^\s{2}(?P<space>\S.*?)\s+(?P<herm>yes|no)\s+(?P<mS20>\d+)\s+(?P<mOm1>\d+)\s+"
    r"(?P<mult>\d+)\s+(?P<computed>\d+)\s+(?P<published>\d+)\s+(?P<ok>[✓✗])\s*$")


def parse_ied() -> tuple[list[dict], int, int]:
    p = REF / "ied_atlas_12.txt"
    if not p.exists():
        die(f"missing {p} -- run checks/bake_reference.py first")
    lines = p.read_text().split("\n")
    try:
        start = next(i for i, l in enumerate(lines) if "VERDICT TABLE" in l)
    except StopIteration:
        die("no VERDICT TABLE in the baked IED output; the parser and the script disagree")
    rows = []
    for line in lines[start:]:
        m = IED_ROW.match(line)
        if m:
            rows.append(m.groupdict())
    if not rows:
        die("VERDICT TABLE found but no rows parsed; the output format changed")
    agree = next((l for l in lines[start:] if "AGREEMENT WITH PUBLISHED VALUES" in l), None)
    if agree is None:
        die("no agreement line in the baked IED output")
    m = re.search(r"(\d+)\s*/\s*(\d+)", agree)
    n_ok, n_tot = int(m.group(1)), int(m.group(2))
    if len(rows) != n_tot:
        die(f"parsed {len(rows)} rows but the script reports {n_tot} cases -- parser drift")
    counted_ok = sum(1 for r in rows if r["ok"] == "✓")
    if counted_ok != n_ok:
        die(f"the script says {n_ok}/{n_tot} agree; the rows say {counted_ok}")
    return rows, n_ok, n_tot


# ------------------------------------------------------------------------ ledger
def read_csv(name: str) -> list[dict]:
    p = LEDGER / name
    if not p.exists():
        die(f"missing {p}")
    with p.open(newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    check_only = "--check" in sys.argv
    GEN.mkdir(parents=True, exist_ok=True)
    written: dict[Path, str] = {}

    ied_rows, ied_ok, ied_tot = parse_ied()
    claims = read_csv("ledger_claim.csv")
    controls = read_csv("ledger_control.csv")
    gates = read_csv("ledger_gate.csv")
    retr = read_csv("ledger_retraction.csv")
    prior = read_csv("ledger_prior_art.csv")
    cites = json.loads((ROOT / "sources" / "citations.json").read_text())

    status = Counter(c["status"] for c in claims)
    gate_status = Counter(g["status"] for g in gates)
    ctl = Counter((c["kind"], c["result"]) for c in controls)
    retr_reason = Counter(r["reason"] for r in retr)

    timings = {}
    tp = REF / "TIMINGS.json"
    if tp.exists():
        timings = json.loads(tp.read_text())

    n_scripts = len(list((ROOT / "scripts").glob("*.py")))

    # ---- numbers.tex : every count the prose uses
    def cmd(name: str, val) -> str:
        return f"\\newcommand{{\\{name}}}{{{val}}}\n"

    nums = ["% generated by checks/render_paper_data.py -- do not edit\n"]
    nums += [cmd("IEDCases", ied_tot), cmd("IEDAgree", ied_ok),
             cmd("IEDHermitian", sum(1 for r in ied_rows if r["herm"] == "yes")),
             cmd("IEDZero", sum(1 for r in ied_rows if r["computed"] == "0")),
             cmd("NumClaims", len(claims)),
             cmd("NumLive", status["live"]), cmd("NumOpen", status["open"]),
             cmd("NumRetracted", status["retracted"]),
             cmd("NumDowngraded", status["downgraded"]),
             cmd("NumSuperseded", status["superseded"]),
             cmd("NumRetractionRecords", len(retr)),
             cmd("NumRetractedNoRecord",
                 len({c["id"] for c in claims if c["status"] == "retracted"}
                     - {r["claim_id"] for r in retr})),
             cmd("NumRecordNotRetracted",
                 len({r["claim_id"] for r in retr}
                     - {c["id"] for c in claims if c["status"] == "retracted"})),
             cmd("NumControls", len(controls)),
             cmd("NumPositivePass", ctl[("positive", "pass")]),
             cmd("NumNegativePass", ctl[("negative", "pass")]),
             cmd("NumInadmissible", sum(v for (k, r), v in ctl.items() if r == "inadmissible")),
             cmd("NumUnrun", sum(v for (k, r), v in ctl.items() if r == "unrun")),
             cmd("NumGates", len(gates)), cmd("NumGatesPassed", gate_status["passed"]),
             cmd("NumGatesOpen", gate_status["open"] + gate_status["not_started"]),
             cmd("NumPriorArt", len(prior)),
             cmd("NumCitations", len(cites["citations"])),
             cmd("NumSources", len(cites["sources"])),
             cmd("NumScripts", n_scripts),
             cmd("NumAntiOverreach", len(read_csv("ledger_anti_overreach.csv"))),
             cmd("LiveHighConf", sum(1 for c in claims if c["status"] == "live"
                                     and int(c["d_level"] or 0) >= 7))]
    # (numbers.tex is written after the cell analysis below, which feeds it)

    # ---- atlas_table.tex
    t = ["% generated by checks/render_paper_data.py -- do not edit\n",
         "\\begin{tabular}{lccccrrc}\n\\hline\n",
         "space & Herm.\\ & $m(S^2_0\\mathfrak p)$ & $m(\\Omega^1)$ & "
         "$\\operatorname{mult}\\varepsilon$ & computed & published & agrees \\\\\n\\hline\n"]
    for r in ied_rows:
        t.append(f"{latex_space(r['space'])} & {r['herm']} & {r['mS20']} & "
                 f"{r['mOm1']} & {r['mult']} & {r['computed']} & {r['published']} & "
                 f"{'yes' if r['ok'] == '✓' else 'NO'} \\\\\n")
    t += ["\\hline\n\\end{tabular}\n"]
    written[GEN / "atlas_table.tex"] = "".join(t)

    # ---- regime_table.tex : the atlas proper, one row per settled regime
    t0 = ["% generated from checks/regimes.py -- do not edit\n",
          "\\footnotesize\n",
          "\\begin{tabular}{@{}>{\\raggedright\\arraybackslash}p{3.4cm}"
          ">{\\raggedright\\arraybackslash}p{2.2cm}"
          ">{\\raggedright\\arraybackslash}p{5.7cm}"
          ">{\\raggedright\\arraybackslash}p{3.3cm}@{}}\n\\hline\n",
          "regime & locally an orbifold? & mechanism & established by \\\\\n\\hline\n"]
    for r in REGIMES:
        t0.append(f"{r['regime_tex']} & {r['verdict_tex']} & {r['mechanism_tex']} & "
                  f"{r['by_tex']} \\\\[4pt]\n")
    t0 += ["\\hline\n\\end{tabular}\n\\normalsize\n"]
    written[GEN / "regime_table.tex"] = "".join(t0)

    # ---- pillars_table.tex : the dimension-four construction, pillar by pillar, with the
    # confidence level each carries IN THE LEDGER.  Generated, because the paper previously
    # said "two links are sketches" while the ledger recorded FOUR claims at the lower
    # level -- an undercount that a hand-written table is exactly how you get.
    PILLARS = [
        ("VAKIL", "A.L2ZIG", "the non-equidimensional complex germ, up to smooth equivalence",
         "input, published (Vakil)"),
        ("IRR", "A.STILDEIRREDUCIBLE", "irreducible $U(2)$ holonomy via $\\sigma\\neq0$",
         "computed here"),
        ("EXH", "A.EXHAUSTIONCLOSED", r"every nearby Einstein metric is K\"ahler--Einstein",
         "the survey's Thm 6.13"),
        ("---", "A.PRECONDS23", "supreme $\\Leftrightarrow$ KE, via Seiberg--Witten",
         "published (LeBrun)"),
        ("FC", "A.FORWARDVIABANACHIFT",
         "$s\\mapsto g_s$ real-analytic --- but the ambient operator the IFT needs is "
         "not constructed",
         "GAP"),
        ("REV", "A.HARMONIC", "$g\\mapsto J$ continuous, independently of FC",
         "written out here"),
        ("INJ", "A.ACROSSBRANCHINJ",
         "$\\varphi$ is locally injective (no $\\pm$ quotient; corrected)",
         "written out here"),
        ("SLICE", "A.SLICEISDEBT", "the Ebin--Palais slice: standard, and not built here",
         "sketch"),
        ("---", "A.FINITEQUOTIENTKEEPS", "the finite quotient keeps the dimension strata",
         "sketch"),
    ]
    by_id = {c["id"]: c for c in claims}
    tl = ["% generated -- do not edit\n\\begin{tabular}{@{}llp{6.1cm}ll@{}}\n\\hline\n",
          "lemma & ledger id & what it supplies & status & level \\\\\n\\hline\n"]
    n_sketch = 0
    for lem, cid, what, pstatus in PILLARS:
        c = by_id.get(cid)
        lvl = c["d_level"] if c else "?"
        if pstatus in ("sketch", "GAP"):
            n_sketch += 1
        tl.append(f"{lem} & \\texttt{{{tex_escape(cid)}}} & {what} & "
                  f"{'\\textbf{sketch}' if pstatus == 'sketch' else pstatus} & {lvl} \\\\\n")
    tl += ["\\hline\n\\end{tabular}\n"]
    written[GEN / "pillars_table.tex"] = "".join(tl)

    nums += [cmd("NumSketchPillars", n_sketch),
             cmd("NumPillars", len(PILLARS))]

    # ---- psi_targets.tex : the second-order positive control, from the closed forms
    # These are the strongest control available for the third-order machinery, because
    # matching a RATIONAL FUNCTION of n across several n cannot happen by accident.  They
    # are computed here, not transcribed, and checks/check_c_protocol.py recomputes them
    # again from COMPUTING_C.md so the paper and that document cannot drift apart.
    from fractions import Fraction

    def psi_so(n):
        return Fraction(-(n + 4) * (7 * n * n + 4 * n + 24), 8 * (n + 1))

    def psi_sp(n):
        return Fraction(-(n - 2) * (7 * n * n - 2 * n + 6), 2 * n - 1)

    tp = ["% generated -- do not edit\n\\begin{tabular}{lrrr}\n\\hline\n",
          "space & $n$ & exact & decimal \\\\\n\\hline\n"]
    for n in (3, 4, 5, 6):
        v = psi_so(n)
        tp.append(f"$SU({n})/SO({n})$ & {n} & $-{abs(v.numerator)}/{v.denominator}$ & "
                  f"{float(v):.6f} \\\\\n")
    for n in (2, 3, 4):
        v = psi_sp(n)
        cell = "$0$" if v == 0 else f"$-{abs(v.numerator)}/{v.denominator}$"
        tp.append(f"$SU({2*n})/Sp({n})$ & {n} & {cell} & {float(v):.6f} \\\\\n")
    tp += ["\\hline\n\\end{tabular}\n"]
    written[GEN / "psi_targets.tex"] = "".join(tp)

    # ---- anti_overreach_table.tex : what the ledger's largest table actually holds
    over = read_csv("ledger_anti_overreach.csv")
    picked = [o for o in over if 40 <= len(o["not_implied"]) <= 105][:8]
    to = ["% generated -- do not edit\n\\begin{tabular}{lp{9.4cm}}\n\\hline\n",
          "claim & does \\emph{not} imply \\\\\n\\hline\n"]
    for o in picked:
        to.append(f"\\texttt{{{tex_escape(o['claim_id'])}}} & "
                  f"{tex_escape(o['not_implied'])} \\\\\n")
    to += ["\\hline\n\\end{tabular}\n"]
    written[GEN / "anti_overreach_table.tex"] = "".join(to)

    # ---- cells_table.tex : the RIGHT sampling unit for the 12/12
    def mech(space: str) -> str:
        if "/SO(" in space:
            return "AI, real type"
        if "/Sp(" in space:
            return "AII, real type"
        return "AIII, Hermitian"

    cells: dict[tuple[str, str], list[str]] = {}
    for r in ied_rows:
        key = (mech(r["space"]), "vanishing" if r["computed"] == "0" else "non-vanishing")
        cells.setdefault(key, []).append(r["space"])
    possible = len({mech(r["space"]) for r in ied_rows}) * 2
    singletons = sum(1 for v in cells.values() if len(v) == 1)
    missing = sorted({(m, v) for m in {mech(r["space"]) for r in ied_rows}
                      for v in ("vanishing", "non-vanishing")} - set(cells))
    t2 = ["% generated -- do not edit\n\\begin{tabular}{llr>{\\raggedright\\arraybackslash}p{6.0cm}}\n\\hline\n",
          "type & $K_g$ & $n$ & spaces \\\\\n\\hline\n"]
    for (m, v), sp in sorted(cells.items()):
        t2.append(f"{tex_escape(m)} & {v} & {len(sp)} & "
                  f"{latex_space(', '.join(sp))} \\\\\n")
    for (m, v) in missing:
        t2.append(f"{tex_escape(m)} & {v} & \\textbf{{0}} & "
                  f"\\textbf{{no control in this cell}} \\\\\n")
    t2 += ["\\hline\n\\end{tabular}\n"]
    written[GEN / "cells_table.tex"] = "".join(t2)

    nums += [cmd("RegimesComputedHere", COMPUTED_HERE),
             cmd("RegimeRows", len(REGIMES)),
             cmd("NumCells", len(cells)), cmd("NumCellsPossible", possible),
             cmd("NumCellsSingleton", singletons),
             cmd("MissingCells", "; ".join(f"{m} / {v}" for m, v in missing) or "none"),
             cmd("GermLayerClaims",
                 sum(1 for c in claims if c["layer"] in ("topological_germ", "analytic_germ"))),
             cmd("AllowedJetClaims", sum(1 for c in claims if c["layer"] == "allowed_jet")),
             cmd("FramingRetracted",
                 sum(1 for c in claims if c["layer"] and c["category"] == "framing"
                     and c["status"] == "retracted")),
             cmd("ArithmeticClaims", sum(1 for c in claims if c["category"] == "arithmetic")),
             cmd("ArithmeticRetracted",
                 sum(1 for c in claims
                     if c["category"] == "arithmetic" and c["status"] == "retracted"))]
    if timings:
        tot_cpu = sum(v["cpu_s"] for v in timings.values())
        nums += [cmd("RefCPUSeconds", f"{tot_cpu:.0f}"),
                 cmd("RefJobs", len(timings)),
                 cmd("IEDCPUSeconds", f"{timings['ied_atlas_12.txt']['cpu_s']:.0f}"),
                 cmd("IEDWallSeconds", f"{timings['ied_atlas_12.txt']['wall_s']:.0f}"),
                 cmd("IEDLoad", f"{timings['ied_atlas_12.txt']['loadavg_1min_at_start']:.1f}")]

    # ---- ledger strata
    for field, fname in (("category", "ledger_category.tex"), ("layer", "ledger_layer.tex")):
        cnt = Counter(c[field] for c in claims)
        live = Counter(c[field] for c in claims if c["status"] == "live")
        ret = Counter(c[field] for c in claims if c["status"] == "retracted")
        t3 = ["% generated -- do not edit\n\\begin{tabular}{lrrr}\n\\hline\n",
              f"{field} & claims & live & retracted \\\\\n\\hline\n"]
        for k, n in cnt.most_common():
            t3.append(f"{tex_escape(k.replace('_', ' '))} & {n} & {live[k]} & {ret[k]} \\\\\n")
        t3 += ["\\hline\n\\end{tabular}\n"]
        written[GEN / fname] = "".join(t3)

    # ---- ledger_table.tex
    t = ["% generated -- do not edit\n\\begin{tabular}{lrl}\n\\hline\n",
         "claim status & count & meaning here \\\\\n\\hline\n"]
    meaning = {
        "live": "asserted, with at least one recorded control",
        "open": "stated as a question; no verdict",
        "retracted": "withdrawn; the reason is recorded",
        "downgraded": "confidence lowered after a check",
        "superseded": "replaced by a later, narrower claim",
    }
    for s, n in status.most_common():
        t.append(f"{tex_escape(s)} & {n} & {tex_escape(meaning.get(s, ''))} \\\\\n")
    t += [f"\\hline\ntotal & {len(claims)} & \\\\\n\\hline\n\\end{{tabular}}\n"]
    written[GEN / "ledger_table.tex"] = "".join(t)

    # ---- controls_table.tex : the FULL partition.  An earlier sentence listed four of the
    # seven cells and read like a total; 219+47+7+8 = 281, not 322, and a reader
    # reconciling it stalls.  A table cannot make that mistake.
    tc = ["% generated -- do not edit\n\\begin{tabular}{llr}\n\\hline\n",
          "control kind & result & count \\\\\n\\hline\n"]
    for (kind, res), n in sorted(ctl.items()):
        tc.append(f"{tex_escape(kind)} & {tex_escape(res)} & {n} \\\\\n")
    tc += [f"\\hline\ntotal & & {sum(ctl.values())} \\\\\n\\hline\n\\end{{tabular}}\n"]
    written[GEN / "controls_table.tex"] = "".join(tc)

    # ---- retractions_table.tex
    t = ["% generated -- do not edit\n\\begin{tabular}{llp{6.2cm}}\n\\hline\n",
         "claim & reason & found by \\\\\n\\hline\n"]
    for r in sorted(retr, key=lambda x: x["claim_id"]):
        t.append(f"\\texttt{{{tex_escape(r['claim_id'])}}} & "
                 f"{tex_escape(r['reason'].replace('_', ' '))} & "
                 f"{tex_escape(r['discovered_by'].replace('_', ' '))} \\\\\n")
    t += ["\\hline\n\\end{tabular}\n"]
    written[GEN / "retractions_table.tex"] = "".join(t)

    # ---- retraction_reasons.tex
    t = ["% generated -- do not edit\n\\begin{tabular}{lr}\n\\hline\nreason & count \\\\\n\\hline\n"]
    for k, n in retr_reason.most_common():
        t.append(f"{tex_escape(k.replace('_', ' '))} & {n} \\\\\n")
    t += ["\\hline\n\\end{tabular}\n"]
    written[GEN / "retraction_reasons.tex"] = "".join(t)

    # ---- bibliography.tex
    t = ["% generated from sources/citations.json -- do not edit\n\\begin{thebibliography}{9}\n"]
    order = ["survey", "vakil", "nagy", "hss", "bhmw"]
    for k in order:
        s = cites["sources"].get(k)
        if s:
            h = s["pdf_sha256"]
            t.append(f"\\bibitem{{{k}}} {tex_escape(s['citation'])}\\\\\n"
                     f"{{\\footnotesize sha256 \\path{{{h[:16]}}}\\allowbreak"
                     f"\\path{{{h[16:32]}}}\\ldots}}\n")
    t += ["\\end{thebibliography}\n"]
    written[GEN / "bibliography.tex"] = "".join(t)

    # ---- quotes.tex : the only text reproduced from the sources
    t = ["% generated from sources/citations.json -- do not edit\n",
         "\\begin{tabular}{llp{7.4cm}}\n\\hline\nid & source & verbatim quote "
         "(plain / -layout line) \\\\\n\\hline\n"]
    for c in cites["citations"]:
        loc = f"{c.get('line_plain') or '--'} / {c.get('line_layout') or '--'}"
        t.append(f"\\texttt{{{tex_escape(c['id'])}}} & \\cite{{{c['source']}}} & "
                 f"``{tex_escape(c['quote'])}'' \\hfill \\texttt{{{loc}}} \\\\\n")
    t += ["\\hline\n\\end{tabular}\n"]
    written[GEN / "quotes.tex"] = "".join(t)

    # ---- reproduction_table.tex
    if timings:
        t = ["% generated from reference/TIMINGS.json -- do not edit\n",
             "\\footnotesize\n\\begin{tabular}{@{}p{4.5cm}p{6.9cm}rrr@{}}\n\\hline\n",
             "script & establishes & wall\\,s & CPU\\,s & load \\\\\n\\hline\n"]
        for name, v in timings.items():
            t.append(f"\\path{{{v['script']}}} & "
                     f"{tex_escape(v['establishes'])} & {v['wall_s']:.0f} & "
                     f"{v['cpu_s']:.0f} & {v['loadavg_1min_at_start']:.1f} \\\\\n")
        t += ["\\hline\n\\end{tabular}\n"]
        written[GEN / "reproduction_table.tex"] = "".join(t)

    # ---- ATLAS.md : the same atlas as markdown, for readers who never open the PDF
    md = ["<!-- generated by checks/render_paper_data.py -- do not edit -->\n",
          "# The atlas\n\n",
          "One row per regime in which the orbifold question has been settled. The last "
          "column is the one that matters: whether this artifact computed the result, or is "
          f"repeating someone else's. **{COMPUTED_HERE} of {len(REGIMES)} rows are ours.**\n\n",
          "| regime | locally an orbifold? | mechanism | established by |\n|---|---|---|---|\n"]
    for r in REGIMES:
        md.append(f"| {r['regime_md']} | {r['verdict_md']} | {r['mechanism_md']} | "
                  f"{r['by_md'].format(AGREE=ied_ok, CASES=ied_tot)} |\n")
    md += ["\n## The instrument, row by row\n\n",
          f"Instrument agreement with published values: **{ied_ok}/{ied_tot}**.\n\n",
          "| space | Hermitian | m(S²₀𝔭) | m(Ω¹) | mult ε | computed dim K_g | published | agrees |\n",
          "|---|---|---|---|---|---|---|---|\n"]
    for r in ied_rows:
        md.append(f"| {r['space']} | {r['herm']} | {r['mS20']} | {r['mOm1']} | {r['mult']} "
                  f"| {r['computed']} | {r['published']} | {r['ok']} |\n")
    md += ["\n## Claim ledger\n\n| status | count |\n|---|---|\n"]
    for s, n in status.most_common():
        md.append(f"| {s} | {n} |\n")
    md.append(f"| **total** | **{len(claims)}** |\n")
    md += ["\n## Retractions\n\n| claim | reason | found by |\n|---|---|---|\n"]
    for r in sorted(retr, key=lambda x: x["claim_id"]):
        md.append(f"| `{r['claim_id']}` | {r['reason'].replace('_',' ')} | "
                  f"{r['discovered_by'].replace('_',' ')} |\n")
    written[ROOT / "ATLAS.md"] = "".join(md)

    # ---- RESULTS.md : the claims that matter, each with its evidence and its status
    res = ["<!-- generated by checks/render_paper_data.py -- do not edit -->\n",
           "# Results\n\nThree claims matter. Each is listed with the evidence that supports "
           "it, the status it carries, and what would falsify it. Nothing here is stronger than "
           "the corresponding section of `paper/atlas.pdf`.\n\n"]
    res += [
      "## 1. The deformation instrument reproduces the literature\n\n",
      f"**Claim.** `mult(ε) = m(S²₀𝔭) − m(Ω¹) + 1` agrees with the published `dim K_g` in "
      f"**{ied_ok} of {ied_tot}** cases, spanning both real and Hermitian isotropy type.\n\n",
      "**Evidence.** `reference/ied_atlas_12.txt`, re-derived live by check C2 "
      "(`./verify.sh`, spanning subset) or in full (`--full`).\n\n",
      "**Right-sized.** Twelve rows, but `dim K_g = dim 𝔤 × mult` with `mult ∈ {0,1}`, so each "
      f"row is a one-bit agreement, and the rows fall into only {len(cells)} mechanism cells of "
      f"{possible} possible, {singletons} of them resting on a single space. The missing cell is "
      f"*{'; '.join(f'{m} / {v}' for m, v in missing) or 'none'}*.\n\n",
      "**Falsified by.** Any published `dim K_g` disagreeing with the computed column; check C2 "
      "asserts every row.\n\n",
      "## 2. The leading obstruction cone in the symmetric regime\n\n",
      "**Claim.** For `𝔤 = su(m)` and `𝔤 = 𝔢₆`, the cone cut out by the first *admissible* "
      "homogeneous piece of the Kuranishi map is `{0}` or a single Weyl orbit of rays. Every ray "
      "count is asserted against a closed form (`C(m, m/2)`; `2^k·C(r,k)`).\n\n",
      "**Evidence.** `reference/leading_cone.txt`; check C12 re-executes it and it exits "
      "non-zero on a miss.\n\n",
      "**What it does NOT give.** If the cone is `{0}` you get actual rigidity. If it is a "
      "*ray* you get nothing about the actual germ: several branches can share one tangent ray. "
      "The atlas rows therefore read *undecided*, not *orbifold*.\n\n",
      "**Falsified by.** Three or more ray-orbits surviving the full `Isom(g)` action, in a "
      "realised algebra, in the first *realised* non-zero cone.\n\n",
      "## 3. A candidate non-orbifold Einstein moduli germ in real dimension four\n\n",
      "**Claim.** For Vakil's surface, the Einstein premoduli germ is homeomorphic to the "
      "reduced complex Kuranishi germ, whose singularity type has branches of different "
      "dimension; hence the moduli germ has non-constant local covering dimension.\n\n",
      "**Status. CANDIDATE, and one step is an unfilled gap** — the ambient analytic operator "
      "Lemma FC's implicit function theorem needs is not constructed. Two further steps are "
      "sketches. Never refereed by a human mathematician.\n\n",
      "**Evidence.** `paper/atlas.pdf` §9 states and proves all seven lemmas, each carrying its "
      "status; the table at the head of that section is generated from the ledger.\n\n",
      "**Falsified by.** A failure of the germ equivalence — most plausibly at the gap.\n\n",
      "---\n\n",
      "## What is NOT claimed\n\n",
      "- That the orbifold conjecture is false. Claim 3 is a candidate, not a theorem.\n",
      "- That the symmetric regime is closed. Claim 2 is about tangent cones at one order.\n",
      "- That `c` is known. It is the one number the most dangerous cell reduces to, and it is "
      "not computed.\n",
      "- That anything here has been refereed.\n"]
    written[ROOT / "RESULTS.md"] = "".join(res)

    # ---- RETRACTIONS.md : generated, so it cannot be curated
    ret = ["<!-- generated by checks/render_paper_data.py -- do not edit -->\n",
           "# Retractions\n\nEvery claim this programme withdrew, from the ledger. "
           f"{status['retracted']} claims carry status *retracted*; "
           f"{len(retr)} of them have a recorded reason, and "
           f"{len({c['id'] for c in claims if c['status']=='retracted'} - {r['claim_id'] for r in retr})}"
           " do not. The missing reasons are not reconstructed: inventing one would fabricate "
           "provenance.\n\n",
           "| claim | reason | found by | detail |\n|---|---|---|---|\n"]
    for r in sorted(retr, key=lambda x: x["claim_id"]):
        d = (r.get("detail") or "").replace("|", "/").replace("\n", " ")
        ret.append(f"| `{r['claim_id']}` | {r['reason'].replace('_',' ')} | "
                   f"{r['discovered_by'].replace('_',' ')} | {d[:300]} |\n")
    ret += [f"\n## Downgraded and superseded\n\n{status['downgraded']} claims were "
            f"**downgraded** in confidence after a check, and {status['superseded']} were "
            f"**superseded** by a later, narrower claim. Both are in "
            f"`ledger/ledger_claim.csv`.\n\n",
            "## Corrections made after the artifact was first sealed\n\n",
            "See `LIMITS.md` §6 (two cold readers) and §7 (a referee report: nine findings "
            "accepted after checking them against the primary sources, one rejected, one "
            "recommendation declined). Three of those changed a theorem statement.\n"]
    written[ROOT / "RETRACTIONS.md"] = "".join(ret)

    written[GEN / "numbers.tex"] = "".join(nums)

    # ---- write or compare
    drift = []
    for path, content in written.items():
        old = path.read_text() if path.exists() else None
        if old != content:
            drift.append(path.relative_to(ROOT))
            if not check_only:
                path.write_text(content)
    if check_only:
        if drift:
            print("STALE generated files (regenerate with checks/render_paper_data.py):")
            for d in drift:
                print(f"    {d}")
            return 1
        print(f"generated files current ({len(written)} files)")
        return 0
    print(f"wrote {len(written)} files; changed: {[str(d) for d in drift] or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
