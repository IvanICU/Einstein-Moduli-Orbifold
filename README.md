# An obstruction atlas for Einstein moduli germs

**Is the moduli space of compact Einstein metrics always locally an orbifold?**

> In the symmetric spaces this artifact actually computes — `su(m)` and `E₆/F₄` — the **leading**
> obstruction cone is `{0}` or a single Weyl orbit of rays. That settles the actual germ only in
> the `{0}` case: distinct branches can share one tangent ray, so elsewhere the atlas records the
> germ as **undecided**, not as an orbifold. The single-orbit *count* is not forced by
> equivariance either — a non-realised probe algebra with a second degree-four invariant gives
> **two** orbits, still a line, one short of a germ that would not be an orbifold at all. The only
> route left open, negative Kähler–Einstein, yields a **candidate** counterexample in real
> dimension four which is **not yet a theorem**, and one of whose steps is an unfilled **gap**.

## Read this

**[`paper/atlas.pdf`](paper/atlas.pdf)** — 32 pages, and the only thing you need to open.
§1.3, *Status of the results*, comes before any of the argument and says where it fails.

| section | what it is | status |
|---|---|---|
| [§1](paper/atlas.pdf#nameddest=sec:intro) | the question, the four theorems, **and §1.3: where this fails** | — |
| **[§2](paper/atlas.pdf#nameddest=sec:why)** | **the problem, and why it was attacked this way** — from "which metric is the best one?" down to the choice of route, wrong turns included | — |
| [§3](paper/atlas.pdf#nameddest=sec:question) | what "orbifold" means here, and the one scope caveat on it | — |
| **[§4](paper/atlas.pdf#nameddest=sec:atlas)** | **the atlas on one page**, with a figure | 2 of 8 rows computed here |
| [§5](paper/atlas.pdf#nameddest=sec:instrument) | the deformation instrument, and the control set that had to be repaired | machine-checked, 12/12 vs published |
| [§6](paper/atlas.pdf#nameddest=sec:closure) | the **leading** obstruction cone in the symmetric regime, and how close the probe comes | machine-checked; decides the actual germ only where the cone is `{0}` |
| [§7](paper/atlas.pdf#nameddest=sec:e6) | `E₆/F₄` reduced to one real number `c`, plus the full protocol for computing it | machine-checked; **`c` is not computed** |
| [§8](paper/atlas.pdf#nameddest=sec:dim4)–[§9](paper/atlas.pdf#nameddest=sec:lemmas) | the dimension-four candidate: statement, then all seven lemmas in full | **candidate**; one step is a **gap**, two are sketches; never refereed |
| [§10](paper/atlas.pdf#nameddest=sec:next) | priorities — what to do first, and why the ordering is not the obvious one | — |
| **[§11](paper/atlas.pdf#nameddest=sec:programme)** | **the programme** — every remaining statement, labelled *finite task* / *project* / *open problem*, from here to the end of the problem | — |
| appendices | null test, reproduction, **the ledger**: 281 claims, 22 retracted, 515 anti-overreach rows — and why that is provenance and not proof; citation provenance | apparatus |

Two shorter things, if you would rather not open a PDF:
**[`REPORT.md`](REPORT.md)** is §1's chain of reasoning in markdown — why Einstein metrics,
why their moduli space, why the local question, and why this route.
**[`ATLAS.md`](ATLAS.md)** is the atlas as a plain table, generated from the data.
**[`LIMITS.md`](LIMITS.md)** is every defect I know of, in my own voice, including the ones
I could not fix — and §7 is what an adversarial referee report changed: nine findings accepted
after checking them against the primary sources, one rejected, one recommendation declined.

## The one-line summary of what is and is not established

| | status |
|---|---|
| the instrument `mult ε = m(S²₀𝔭) − m(Ω¹) + 1`, 12/12 against published `dim K_g` | **computed here**, with positive controls on both the vanishing and the Hermitian axis |
| `dim K_g(E₆/F₄) = 78`, Einstein constant `+½`, compact form verified | **computed here** |
| Kostant ⇒ the **leading** obstruction cone, for `su(m)` and `E₆` | **computed here**; every ray count matched to `C(m, m/2)` or `2^k·C(r,k)`. **This does not decide the actual germ** unless the cone is `{0}` |
| whether the single-orbit phenomenon is forced by equivariance | **no** — the `D₄` probe gives two `W(D₄)` orbits, with an exact algebraic proof. Two orbits is still a line, so this does *not* show equivariance fails to force orbifoldness |
| `dim Hom_{E₆}(Sym³𝔢₆, 𝔢₆) = 1` ⇒ `κ₃(X) = c‖X‖²X` | **computed here**, exact integer arithmetic, two independent routes |
| the value of `c` | **not computed** — the most dangerous case is one real number wide, and the number is unknown |
| `κ₂ ≡ 0` on `E₆/F₄` | **published** (Koiso). Reproduced, not discovered |
| survey Thm 6.13, Vakil's Murphy's law, Aubin–Yau | **published**, quoted verbatim, provenance verified |
| Theorem C — the dimension-four non-orbifold germ | **candidate**, and one step is an unfilled **gap** (the ambient operator Lemma FC needs). §9 gives all seven lemmas with their status |
| Theorem B — all dimensions | **conditional** on a hypothesis *implied by* a conjecture published as open in 2026; the converse is not established, so it may be strictly weaker |

## If you want to check it rather than read it

**You need Python 3 with NumPy and SciPy, and nothing else** — no network, no GPU, no
database, no credentials. Exact pinned versions are in `requirements.lock`; any recent
NumPy 2.x / SciPy 1.x should do, and check C1 prints the difference between your versions
and the pinned ones rather than hiding it. If `python3` is not the interpreter that has
them, pass it: `PYTHON=/path/to/python ./verify.sh`.

```sh
./verify.sh             # 15 checks, ~30 s wall
./verify.sh --full      # re-derives all 12 atlas rows live instead of a spanning 4 (~2-5 min)
./verify.sh --falsify   # plants a violation of each check and reports which ones fired
```

It re-derives the instrument live and compares it row by row to the frozen reference,
re-runs the representation theory, regenerates every table in the paper from the exported
ledger and fails on drift, and checks every quotation. It writes only to `out/`;
`reference/` is frozen in code, and one of the checks proves the freeze fires.

Two honest qualifications about that last clause. The quotation check has two halves: the
**structural** half runs offline and always; the **provenance** half — SHA-256 of each source
PDF, and each quote re-located in the extracted text — needs the PDFs, which are not
redistributed here, so it reports itself as *not run* until you fetch them. And `--falsify`
is a report, not a guarantee: it prints which planted violations were caught, and if an arm
of it ever goes dead you will see `MISS` rather than silence. As shipped, all of them fire.

### What reproduces, and to what grade

| grade | meaning | here |
|---|---|---|
| 1. result | the same numbers come out | **yes** — `./verify.sh`, 13 checks, ~25 s |
| 2. phenomenon | the numbers move but the effect survives | **yes** — every ray count is asserted against a closed form, not against a stored value |
| 3. method | it transfers to another space/algebra | **partly** — the instrument runs on any `su(n)` symmetric pair; the `E₆` route is specific |
| 4. conclusion | an outsider verifies the explanation rests on no hidden assumption | **no**, and that is the honest ceiling: the mathematics of §8–§9 is not machine-checkable and has never been refereed |

**Platforms.** Developed and run on Linux x86-64, Python 3.12. Nothing is OS-specific: pure
Python plus NumPy/SciPy/SymPy, no compiled extensions, no GPU, no network. `pdftotext` (poppler)
is needed only for the optional provenance check, and `pdflatex` only to rebuild the PDF, which
is shipped built.

**Cost.** `./verify.sh` is ~25 s wall. `--full` re-derives all 12 atlas rows: about 1700
CPU-seconds of BLAS-parallel work, which was 99 s wall on 24 threads at load 3 and 377 s wall at
load 7 — see `reference/TIMINGS.json`, which records wall, CPU and the machine's load for every
baked job, because a wall-clock figure without a load figure beside it is not reproducible.

**Known failure modes.** `python3` without NumPy → four checks fail immediately and by name; pass
`PYTHON=/path/to/python`. A different NumPy/SciPy than the pinned pair → check C1 prints the
difference rather than hiding it, and C2/C4 still compare your numbers to the pinned run. No
PDFs in `sources/pdf/` → the citation check reports its provenance half as *not run*. Running a
script directly writes a `__pycache__`; the handle sets `PYTHONDONTWRITEBYTECODE`.

`scripts/` holds the 17 computations the paper depends on and nothing else.
`ledger/` holds the claim database as CSV and as a full `pg_dump`.
`MANIFEST.json` records the source commit, every exclusion with a reason, and every
correction pushed back upstream.

## For whoever publishes this

**[`SEAL.md`](SEAL.md)** is the handoff: what may and may not be said about this (it must not be
presented as containing a theorem), the two commands that must be green before it goes out, the
files that must not leak, and where each venue is or is not appropriate. Read it before writing
any blurb.

## Provenance

Sealed 2026-07-26 from a research repository at commit `7789ffe`, which is deliberately
**not** cleaned up — it is the lab notebook, and its 96 markdown files of self-correction
are the record (the count is recorded in `MANIFEST.json`, which is where this artifact keeps
facts about a repository it does not ship). Building this artifact meant running that repository before reading it, which
surfaced seven defects; they are the first section of `LIMITS.md`, and four of them were
repaired upstream.

The five primary PDFs are **not redistributed** (`THIRD_PARTY.md`).
`sources/fetch_sources.sh` fetches them from arXiv; `checks/check_citations_online.py` then
verifies all five SHA-256 hashes and re-locates all 40 quote/line pairs. That was run by the
author with the PDFs present and passes.

Code and prose: MIT (`LICENSE`). Quotations from the sources are short excerpts used for
identification and verification.
