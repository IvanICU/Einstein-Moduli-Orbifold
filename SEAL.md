# SEAL — handoff to whoever publishes this

Sealed 2026-07-26. This file is for the agent or person who takes the artifact from here. It does
not require reading the mathematics.

---

## 1. What this is, in one line

A 31-page mathematics paper with its computations, its claim ledger, and a one-command verifier,
on the open question of whether Einstein moduli spaces are always locally orbifolds.

## 2. Publishable as-is? Yes, with one condition

**Condition: it must not be presented as containing a theorem.** The dimension-four result is a
**candidate** with one unfilled analytic gap, and the paper says so in its abstract, its §1.3, its
`RESULTS.md`, and its `LIMITS.md`. Any blurb, post, or listing that drops that word
misrepresents it.

Safe descriptions, in decreasing length:

> An obstruction atlas for Einstein moduli germs: a machine-checked deformation instrument, a
> leading-order result on the symmetric regime, a candidate non-orbifold germ in dimension four
> with its gap named, and a programme for finishing the problem.

> A verified computational atlas plus a candidate counterexample — not yet a theorem — for the
> open question of whether Einstein moduli spaces are locally orbifolds.

> Einstein moduli germs: what is settled, what is one number away, and what is still a candidate.

**Do not** use: "disproves the orbifold conjecture", "first counterexample", "proves", "solves".
The paper's own §1.3 exists to prevent exactly those.

## 3. Where to publish, and what changes per venue

| venue | what to ship | change needed |
|---|---|---|
| a public git host | the whole directory | none; `README.md` is the landing page |
| arXiv | **not yet** — it would be read as a claimed theorem, and the gap in Lemma FC makes that indefensible | close Problem 12.1 first |
| a personal site / portfolio | `paper/atlas.pdf` + `README.md` + `RESULTS.md` | none |
| a talk or thread | `REPORT.md` is written for exactly this: the chain of reasoning without the apparatus | none |

## 4. Pre-flight, mechanical

```sh
./verify.sh              # must print: 13 passed, 0 failed
./verify.sh --falsify    # must print: all 19 planted violations were caught
```

Both were green at seal time on Python 3.12.13 / NumPy 2.5.1 / SciPy 1.18.0. If either fails, do
not publish — a failing check means something drifted after sealing, and the failing check names
what.

Also confirm, because these are the ways an artifact leaks:

- `sources/pdf/` contains only `README.md`. **The five primary PDFs must not be redistributed**
  — see `THIRD_PARTY.md`; arXiv's licence does not grant it.
- no `__pycache__`, no `_cache/`, no `out/`, no `*.aux`/`*.log` in what you upload.
- no absolute paths and no usernames. The check, excluding this file, which quotes the pattern:
  ```sh
  grep -rn "/home/" --include='*.py' --include='*.md' --include='*.tex' --include='*.sh' . \
    | grep -v 'ledger/' | grep -v 'SEAL.md:'
  ```
  It should return nothing. (`ledger/` is excluded because the exported claim text quotes paths
  from the research repository; that is provenance, not a live path.)

## 5. What is in here

| | |
|---|---|
| `README.md` | the landing page; reading order, status table, what reproduces and to what grade |
| `paper/atlas.pdf` | the paper. §1.3 is the status; §12 is the programme; appendices are apparatus |
| `paper/atlas.tex` + `paper/generated/` | source; every count and table is `\input` from `generated/`, rendered by `checks/render_paper_data.py` |
| `RESULTS.md` | the three claims, each with evidence, right-sizing, and its falsifier — generated |
| `RETRACTIONS.md` | every withdrawn claim — generated, so it cannot be curated |
| `LIMITS.md` | every known defect in the author's voice; §6 two cold readers, §7 a referee report |
| `REPORT.md` | the chain of reasoning, terminal-readable |
| `ATLAS.md` | the atlas as a table — generated |
| `COMPUTING_C.md` | the protocol for the one number the hardest case reduces to |
| `scripts/` | 17 computations, nothing else |
| `reference/` | the frozen outputs, with wall/CPU/load per job; **never overwritten by a reader's run** |
| `ledger/` | 281 claims, 322 controls, 515 anti-overreach rows: CSV + a full `pg_dump` |
| `checks/` | the 13-check handle, its 19-mutation falsifier, the generators, the reference baker |
| `sources/citations.json` | 18 quotations, each with its PDF's SHA-256 and its line under both `pdftotext` modes |
| `MANIFEST.json` | source commit, every exclusion with a reason, every correction pushed back upstream |
| `LICENSE`, `THIRD_PARTY.md`, `requirements.lock` | MIT; third-party inventory; pinned versions |

## 6. Provenance

Cut from `research.riemannian.einstein-moduli.local-classicality.program.xl.academic.editable`
at commit **`7789ffe`**. Five defects found while sealing were fixed **in the source repository**
as well, so the artifact is ahead of the cut commit on those five points:

```
f1ff3c6  the E6/F4 entry control had silently stopped running (dead /tmp path)
73cfb42  exp003 died on a print statement, after computing correctly
112bde2  the runner named "controlled" has a control set that misses the failure axis
34d35f1  every line-number citation points into a text extraction the repo does not ship
390d9e2  the germ is Z, not Z/±  —  and Lemma REV had been contradicting the claim for five days
```

The source repository is **not** cleaned and must not be: it is the lab notebook, and its
self-corrections are the record.

## 7. The one thing to say if someone asks how good it is

The honest answer is in the artifact and it is unusual, so it is worth quoting rather than
paraphrasing:

> The problem is real and stated open in the 2026 literature. The dimension-four route is short
> and strong. The dimension-four *proof* is not finished — one step has no construction behind it.
> The symmetric-regime result is about tangent cones, not germs. The decisive number is not
> computed. Nothing has been refereed by a human mathematician.

Three independent adversarial readings — two cold readers and one full referee report — moved the
work downward each time, and every movement is recorded in `LIMITS.md` with what was accepted,
what was rejected, and what was declined. That record is the artifact's strongest feature and it
should be pointed at, not hidden.

## 8. What is explicitly NOT your job

Filling the gap, computing `c`, or getting a referee. Those are §12 of the paper. This seal covers
the artifact only.
