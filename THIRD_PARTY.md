# Third-party inventory

## Primary sources — cited, quoted, NOT redistributed

Five papers carry the published results this artifact depends on. The PDFs are **not**
included. arXiv's non-exclusive distribution licence grants arXiv the right to distribute;
it does not grant a third party the right to redistribute, and the default arXiv licence is
not an open-content licence. `sources/fetch_sources.sh` retrieves them from arXiv, and
`checks/check_citations_online.py` then verifies every SHA-256 recorded in
`sources/citations.json` and re-locates every quotation.

| identifier | authors, title | how it is used here |
|---|---|---|
| arXiv:2507.18463v3 | P. Schwahn, U. Semmelmann, *Einstein metrics, their moduli spaces and stability* | the open question; the definition of "orbifold"; Thm 6.13 (Lemma EXH); Thm 9.8(i) (the five families — it states no dimensions); §9.3 (`ε(g) ≅ 𝔤`, from which the published `dim K_g` values follow); Cor. 2.22 (the exact sequence behind the instrument, and the standard-sphere hypothesis) |
| arXiv:math/0411469v1 | R. Vakil, *Murphy's law in algebraic geometry: badly-behaved deformation spaces* (Invent. Math. 164, 2006) | the non-equidimensional germ and very ample `K` |
| arXiv:2606.04501v1 | P.-A. Nagy, *Third order Einstein deformations for Kähler-Einstein metrics* | Conjecture 1.1 = the hypothesis `H`; the order-three shift |
| arXiv:2412.08770v2 | S. J. Hall, P. Schwahn, U. Semmelmann, *Sandwich operators and Einstein deformations of compact symmetric spaces related to Jordan algebras* | second-order integrability, closed for all irreducible symmetric spaces |
| arXiv:2102.07168v2 | W. Batat, S. J. Hall, T. Murphy, J. Waldron, *Rigidity of SU_n-type symmetric spaces* | the Chevalley/Broer reduction; Derdziński–Gal, which anticipated a retracted claim |

Each title fragment above is asserted against the paper's own text by
`checks/build_citations.py`, because the first version of this table carried an **invented**
title for arXiv:2102.07168 and an inverted author order for the survey. That is a check
which can fail, and it did.

**Quotations.** Fourteen short excerpts appear in `paper/atlas.tex` and
`sources/citations.json`, each one to two lines, used to identify and verify the results
relied on. No source is reproduced in substance.

**Also read but not depended on here.** The source repository holds a further ~25 papers
(Fujiki–Schumacher, Catanese, DeTurck–Kazdan, LeBrun, Tosatti–Weinkove, Kerékjártó,
Engelking, Schumacher). They are journal- or publisher-copyright, are not redistributed, and
no claim in this artifact's paper is stated on their authority without also being covered by
one of the five above.

## Software

| component | licence | role |
|---|---|---|
| Python 3.12 | PSF | interpreter |
| NumPy 2.5.1 | BSD-3-Clause | all linear algebra |
| SciPy 1.18.0 | BSD-3-Clause | sparse eigensolvers (`hom_fast.py`), `optimize` (`exp014`) |
| poppler-utils / `pdftotext` 26.01.0 | GPL-2.0-or-later | **optional**, provenance check only; invoked as an external binary, not linked |
| PostgreSQL | PostgreSQL Licence | **optional**; produced `ledger/einstein_classicality.dump.sql`. Not needed to verify |
| TeX Live / pdfTeX | permissive (LPPL and others) | builds `paper/atlas.pdf`, which is also shipped built |

No vendored third-party source code. `scripts/` is entirely first-party.
