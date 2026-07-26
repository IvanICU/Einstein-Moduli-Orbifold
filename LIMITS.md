# Limits

**If you find a limitation that is not here, it is one I missed rather than one I hid.**

This is written in my own voice, sealed 2026-07-25. It has seven parts: what broke when I ran
the source repository before reading it (§1), the mathematical limits of the result (§2), the
defects in the bookkeeping itself (§3), the four closure actions I ran and what each one
shrank (§4), the things I could not fix and pinned instead (§5), what two cold readers
found when they were sent in with no context (§6), and what a referee report changed (§7).

---

## §1 What running it first found

I did not start from the README. I rebuilt the environment, ran 72 of the 75 Python files in `experiments/`
(the four cache-writing ones were run individually, to avoid side effects in a bulk sweep),
re-derived the headline numbers, rebuilt the database from its own committed SQL, and
checked the citations against the PDFs. Seven defects, all reproduced on 2026-07-25:

| # | defect | status |
|---|---|---|
| 1 | **The database cannot be rebuilt from the repository.** Live: 281 claims / 322 controls / 29 gates / 25 manifolds. Rebuilt into a scratch database from `data/schema.sql`, `data/seed.sql`, `db/ledger_*.sql`: **26 / 42 / 12 / 16**, with 12 foreign-key errors (`ledger_update_20260721.sql` sorts after `…e.sql`, so it runs last and its parents are missing). 255 of 281 claims existed only inside one PostgreSQL instance — and the project's own rule is that the database is the source of record, with the paper's status table rendered from it. | **fixed in this artifact**: the whole database is exported as CSV *and* as a full `pg_dump`, and every table in the paper is rendered from the CSV, so the ledger now travels. The SQL-replay gap itself is upstream and unfixed. |
| 2 | **`exp009_e6f4_entry_control.py` read a dead session scratchpad.** It loaded `/tmp/<per-session dir>/e6_compact.npz`; two more scripts wrote there. The directory was long gone, so the control certifying `dim K_g(E₆/F₄) = 78` had silently stopped running. Fixing the path revealed a **second** independent break: the script imports `hom_fast`, which was not on its path. | **fixed both ends and pushed upstream.** All paths now resolve through one module, `scripts/artifact_paths.py`. `dim K_g = 78` is re-derived in `reference/e6f4_entry_control.txt`. |
| 3 | **Citation line numbers pointed at a text extraction the repository does not ship.** `literature/survey.txt` is byte-identical to `pdftotext survey.pdf` (2578 lines by `wc -l`); the cited `l.1479` for Theorem 6.13 is correct only under `pdftotext -layout` (2819 lines). Under the shipped extraction line 1479 is a Lichnerowicz eigenvalue statement — plausible enough that nobody noticed. Same for the Nagy citations; the Vakil citations resolve in the shipped plain text. 92 line-number citations across the markdown, against two extractions, neither named. **Every quotation was verbatim correct. Every pointer was unusable.** | **fixed in this artifact**: it cites quotes, not lines. `sources/citations.json` records each quote with the SHA-256 of its PDF and its line under *both* modes, as script output. `checks/check_citations_online.py` verified 5 hashes and 40 quote/line pairs today. |
| 4 | **`exp003_su3so3_ied.py` crashes** with `NameError: name 'i' is not defined` in a print statement at line 390, after computing correctly. | **fixed upstream**; the script is not part of this artifact's argument, so it is not shipped. |
| 5 | **The runner named `run_ied_controlled.py` ships the control set that had already been proven false.** It prints "Controls passed: 5/5 ⇒ predictions are admissible" over types AI and AII only. Type AIII — Hermitian, where the uncorrected formula gives CP² → 8 instead of 0 — is absent. The corrected 12-case runner is `run_ied_full.py`, which is *not* the file called "controlled". | **refused from this artifact**, with a warning banner pushed into the file upstream. |
| 6 | **The named deliverable was nearly empty as a database object**: the view `public.obstruction_atlas` has 3 rows; `kuranishi_germ`, `stability` and `lichnerowicz_spectrum` have 0. The substance is in the `ledger` schema, which the top-level documentation never mentions. | **renamed and re-sourced**: the atlas in this artifact is the instrument's own 12-row table plus the ledger, both generated, both stating their own row counts. |
| 7 | **No fast entry point existed.** Of the 72 swept, 3 exceed 240 s and one — `exp046_second_order.py` — consumed **11.97 GB** of RSS before being killed by a 12 GB limit at 619 s. | **fixed**: `./verify.sh` is the entry point. `exp046` is not shipped; see §5. |

---

## §2 Mathematical limits

1. **Theorem C is a candidate, not a theorem, and one step is a gap.** The paper's
   [§9](paper/atlas.pdf#nameddest=sec:lemmas) states and proves all seven lemmas. **The gap is
   Lemma FC's**: the ambient real-analytic operator its implicit function theorem needs is not
   constructed. Beyond it the Ebin–Palais slice is invoked rather than built, and the
   finite-quotient step is verified on one concrete action only. An earlier version of this file
   said *two*; the ledger records four, and the paper's table is generated from the ledger so
   the count cannot drift again. Nothing here has been refereed. The correct reading is: "a
   specific construction that, if those four steps hold, answers the survey's open question
   in dimension four."

2. **The decisive scalar `c` is not computed.** §5 of the paper reduces `E₆/F₄` from a
   78-dimensional Kuranishi map to one real number, then stops. Same for the other four
   families: five scalars, none computed. The atlas does not decide its own most dangerous
   cell, and no amount of the surrounding apparatus substitutes for that number.

3. **The closure in [§6 of the paper](paper/atlas.pdf#nameddest=sec:closure) is leading-order, and about *allowed* cones in a *tested* set.** It
   says nothing about which jets are realised, about orders above the first non-vanishing
   one, about reducible or non-adjoint `K_g`, or about non-homogeneous deformations. A
   stronger version of this claim was retracted for exactly that over-reach
   (`B.CLOSED` → `B.CONE`, with explicit scope).

4. **Theorem B is conditional on `H`**, which is *implied by* Conjecture 1.1 of
   arXiv:2606.04501 — that conjecture's part (iii) states exactly that the nearby Einstein
   metrics are Kähler–Einstein. The **converse is not established**, so `H` may be strictly
   weaker than the conjecture. This artifact said "equivalent to" until an adversarial
   reader checked the conjecture's actual statement; the correction makes Theorem B's
   hypothesis *easier* and the "three open questions are one" unification *weaker* — they
   share a hypothesis, which is not the same as being the same question. Only real
   dimension four is unconditional, and only via Seiberg–Witten.

5. **The instrument's derivation excludes the standard sphere**, and one row uses it — see
   §4.2. The value is right; the licence for it is not.

6. **Nothing here was refereed by a human mathematician.** The adversarial checks were run
   by me and by independent language-model agents with no shared context. That is a real
   discipline — it caught the fabricated citation, the false acquittal and the
   over-correction listed in the ledger — and it is not peer review.

---

## §3 Defects in the bookkeeping

- **10 of the 22 retracted claims carry no retraction record**, and **3 retraction records
  point at claims whose status is not `retracted`**. I did not invent reasons for the ten:
  writing a plausible reason for a withdrawal whose reason was never recorded would
  fabricate provenance. Both counts are asserted by check C6, so if either moves the handle
  fails.
- **7 controls are recorded `inadmissible` and 8 `unrun`.** They are carried as defects, not
  folded into the pass count. A measured zero from an instrument never shown to return
  non-zero is not a measurement.
- **The confidence levels in the ledger are self-assigned.** They record who checked a claim
  and how, which is useful, but a self-reported confidence is not an external verdict, and
  none of them should be read as one.
- **`ied_casimir.analyse_space` prints its sanity residuals and proceeds regardless.** They
  are diagnostics, not gates; nothing inside the instrument refuses a non-symmetric input.
  `checks/null_test.py` supplies the missing enforcement layer explicitly, and check C10
  runs it.

---

## §4 The four closure actions, and what each one shrank

Each was chosen because it could have killed the claim. Each of the four shrank it.

### 4.1 The uncertainty was computed at the wrong unit

"12/12" reads as twelve independent successes. The sampling unit is not a space; it is a
*mechanism*. Disaggregated by (type × vanishing):

| cell | n | spaces |
|---|---|---|
| AI real, non-vanishing | 3 | SU(3)/SO(3), SU(4)/SO(4), SU(5)/SO(5) |
| AII real, non-vanishing | 1 | SU(6)/Sp(3) |
| AII real, **vanishing** | 1 | SU(4)/Sp(2) ≅ S⁵ |
| AIII Hermitian, non-vanishing | 4 | Gr₂(C⁴), Gr₂(C⁵), Gr₂(C⁶), Gr₃(C⁶) |
| AIII Hermitian, vanishing | 3 | CP², CP³, CP⁴ |

**Five cells of six possible, two of them n = 1.** The missing cell is *type AI with
vanishing `K_g`* — the instrument has never been shown to return zero on a real-type
non-Hermitian space. So the honest statement is: validated on five mechanism classes, twelve
rows, with two classes resting on a single space each. Not twelve independent tests.

### 4.2 The strongest opponent: the negative control is outside the theorem's scope

The exact sequence the formula comes from (`survey` Cor. 2.22 — see §7, the number was
wrong here too) carries the hypothesis that
`G/H` is **not isometric to the standard sphere**. The row used as the vanishing control in
the real-type class is `SU(4)/Sp(2) ≅ S⁵` — which *is* the standard sphere with its
symmetric metric. So the instrument's negative control in that class sits exactly where its
derivation does not apply. The answer (`0`) is correct, since S⁵ is rigid, but it is not
licensed by the corollary quoted for it: it is a coincidence-shaped pass.

What survives: the vanishing axis still has three legitimate controls (CP², CP³, CP⁴, none of
them spheres), so the instrument's ability to return zero is genuinely established — in the
Hermitian class only. Combined with §4.1, the gap is the same gap: no legitimate vanishing
control of real type.

### 4.3 The instrument can return null — and my prediction about why was wrong

I predicted the `+1` in `mult(ε) = m(S²₀𝔭) − m(Ω¹) + 1` floors the instrument above zero,
so that structureless noise would yield `dim K_g = dim 𝔤` and no zero it ever reported would
be admissible. I wrote that assertion into `checks/null_test.py`, ran it, and it failed my
prediction: on random skew generators, across four seeds,

```
Hom_H(𝔭, S²₀𝔭) = 0    Hom_H(𝔥, S²₀𝔭) = 0    End_H(𝔭) = 1    Hom_H(𝔥, 𝔭) = 0
⇒ mult = (0+0) − (1+0) + 1 = 0,   dim K_g = 0
```

`End_H(𝔭)` always contains the identity, so the subtracted term is never zero, and *that* is
what supplies the null response. The instrument does return null on noise. Half the worry
survived, though — see §3, last bullet — and the four structural gates that do the
discriminating also reject a near-miss (an involution perturbed by 10⁻⁴), which a plain
noise test would not have caught.

### 4.4 Disaggregating the ledger moves the weight to the unproven half

| by category | total | live | retracted |
|---|---|---|---|
| theorem | 141 | 95 | 8 |
| framing | 122 | 76 | 13 |
| arithmetic | 12 | 11 | 1 |
| implementation | 6 | 5 | 0 |

| by layer | claims |
|---|---|
| topological_germ | 75 |
| analytic_germ | 75 |
| instrument | 67 |
| deformation_functor | 33 |
| realized_jet | 17 |
| cokernel_obstruction | 9 |
| allowed_jet | 5 |

Two things fall out. **Retractions concentrate in `framing`** (13 of 22) and almost never in
`arithmetic` (1 of 12): what kept being wrong was how the problem was set up, not what was
computed. And **150 of 281 claims sit on the two germ layers** — the dimension-four material,
the part that is *not* machine-checked — while `allowed_jet`, the layer carrying the
leading-order closure that *is* machine-checked, holds 5. The pooled figure "281 claims"
therefore describes the unproven half far more than the proven one.

---

## §5 What I could not fix, and pinned instead

- **`exp046_second_order.py` has unbounded memory growth.** 11.97 GB RSS, killed at 619 s
  under a 12 GB limit. It may complete on a larger machine; I do not know what it produces,
  so I will not describe its output. Not shipped, and no claim in this artifact rests on it.
  `check1_koiso_psi.py` (744 s) and `exp017_kappa3_corrected.py` (234 s) do complete but are
  too slow for the handle and are not shipped.
- **The database's SQL-replay path is broken upstream** (defect 1). This artifact routes
  around it with a dump and CSVs; it does not repair the `db/ledger_update_*.sql` sequence,
  because the correct fix is a re-ordering whose intent only the original ordering knows.
- **The 10 retraction reasons that were never written down are gone.** Pinned as a count,
  asserted by C6, not reconstructed.
- **The Pardini cover formulae behind the signature computation are quoted, not verified**,
  and only the `p = 2` example is covered. That caveat is printed by the script itself
  (`reference/vakil_signature.txt`) and I have not closed it.
- **`exp013`'s independence control is monotone in the sample size**, so it passes by being
  under-sampled: `max|cos| < 0.999` over 50 random points, and a maximum can only grow. At
  n = 5000 the same script prints `FAIL -- collapsed everywhere`. I have not replaced it
  with a sound statistic, because the right one is a null distribution and that is a
  separate piece of work; the claim it was meant to support (the two generators are not
  parallel) is probably true and is not established here. Nothing in the handle runs
  `exp013`'s control as evidence.
- **The primary PDFs are not redistributed** (see `THIRD_PARTY.md`), so the provenance half
  of the citation check needs one network fetch. The structural half runs offline. This is a
  licensing constraint, not a defect I chose.

---

## §6 What two cold readers found

Before sealing, two readers with no context and no knowledge of me were sent in: one told to
get to a number they could check themselves and narrate exactly where they fell off, one told
to assume I was making weak work look strong. Their findings are recorded here whether or not
they were fixed, because a defect the author names costs a fraction of the same defect a
reader discovers.

### Reader A — "get to a number you can check yourself"

Confidence rose at first read, at the headline, at the paper, and at the number-tracing;
it fell twice.

**It fell at *can I run it*.** `./verify.sh` on a stock `python3` gave four immediate
failures, because the README promised four things you do *not* need — no network, no GPU,
no database, no credentials — and never once said the word **NumPy**. A four-clause promise
about absences with no clause about the one presence. The stated runtime was also wrong by
twentyfold. **Fixed**: the run section now leads with the requirement and the `PYTHON=`
escape hatch, and the timings are measured.

**It fell at *falsify your own checker*, and this is the one that mattered.** `--falsify`
exited FAILED with `1 of 14 mutations were NOT caught: C9` — and the reader then proved the
report was *misattributed*. The mutation string still carried a LaTeX-escaped path
(`ied\_atlas\_12.txt`) from before the paper switched to `\file{}`; the `replace` was a
silent no-op, so nothing was mutated, so C9 correctly passed, and the harness blamed C9.
A dead falsifier arm convicting a working check — a false conviction inside the file whose
whole job is to prevent them. **Fixed**: the mutation now asserts its target exists before
mutating, so a stale mutation fails loudly instead of accusing the wrong check.

**Four numbers in prose had drifted**, all of them in the prose *about* the checks — the one
surface the checks were not watching: `verify.sh` said "nine checks" for ten, the README said
"five defects" over a seven-row table and "14 quotations" after two more were added.
**Fixed, and generalised**: check **C11** now asserts twelve numbers written into `README.md`
against the things they describe, and `checks/falsify.py` plants a drifted count to prove it
fires. C11 caught its own arrival — adding it made "10 checks" stale.

**One sentence read as a partition and was not**: "322 controls: 219 positive and 47 negative
passing, 7 inadmissible and 8 never run" sums to 281, the missing 41 being the `entry`,
`method` and `null` kinds. Nothing false, but a reader reconciling it stalls. **Fixed**: the
paper now prints the full seven-cell table, generated.

**What the reader independently confirmed** (worth recording, because it is the part I cannot
attest to myself): the E₆ plethysm re-derived by a *different* construction of the root system
and a *different* algorithm — Bourbaki ℝ⁸ realisation with Freudenthal multiplicities and
highest-weight peeling, against my Brauer alternating sum — giving `S²(adj)` with adjoint
multiplicity 0 and `S³(adj)` with multiplicity 1, and closing with a sum rule my method cannot
produce (`82160 = C(80,3)`). All twelve atlas rows checked by hand for
`dim 𝔥 + dim 𝔭 = dim 𝔤` and `dim S²₀𝔭 = p(p+1)/2 − 1`, and row 1 fully re-derived from
`S²(V₂) = V₄ ⊕ V₂ ⊕ V₀`. Every ledger count recounted from the raw CSVs. `reference/` verified
byte-identical after two full runs and a direct script invocation.

Rating given: **8/10**, the point off for the falsifier arm.

### Reader B — "assume the author is making weak work look strong"

This reader was told to find where the polish is covering a hole. It found the hole, and the
hole was in the place the whole artifact was pointing away from. Its central observation is
worth stating in its own words before mine: **quality tracked the checked perimeter exactly.
Everything a check could see was correct; everything it could not see had defects.** That is
what a verification suite optimised as a display rather than as an instrument produces, and
it is the most useful thing anyone has said about this artifact.

**The only claimed positive result was checked by nothing.** Four of the ten baked outputs —
including `leading_cone.txt`, which carries §4, the artifact's one positive claim — were
neither re-run, nor grepped, nor parsed. The reader overwrote that file with the sentence
*"THE LEADING CONE IS 7-DIMENSIONAL. WORLD A. THE CLOSURE IS FALSE."* and the handle
reported `10 passed, 0 failed`. Deleting `exp009_e6f4_entry_control.py` entirely also left
it green. **Fixed**: check **C4** now covers all ten baked outputs with content-bearing
needles, and a new check **C12** re-*executes* every fast script and requires exit 0. Two
new falsification mutations cover both.

**And that unchecked solver was a false-null machine.** `solve_cone` is random multistart
least-squares, and every verdict in §4 has the form "no solution found ⇒ the cone is empty"
— the exact shape of instrument this programme had already been burned by once. Its shipped
ray counts were **69** where the closed form gives `C(8,4) = 70`, **79** where
`2³·C(5,3) = 80`, and **30–31** where `2⁵ = 32`. All three printed `ok`, because the `ok`
flag never looked at the ray count. I reproduced all three. **Fixed**: every ray count is
now asserted against its closed form, the multistart budget was raised to a value at which
the assertions pass (1500 suffices; 2500 is used), and the script exits non-zero on a miss.
A mutation starving the solver back to the old budget is in the falsifier.

**The escape hatch had fired and the counter could not see it.** The `D₄` probe — built
explicitly to ask whether the tameness is structural or an accident of which algebras occur
— was counted with `sorted|xᵢ|`, the invariant of `W(B₄)`. The probe's potential contains
the Pfaffian `∏xᵢ`, which is invariant only under *even* sign changes: the correct group is
`W(D₄)`, of index two. Counted correctly, the probe returns **two** orbits in every nonempty
row, not one. I verified this independently before changing anything. **This is not a
bookkeeping fix — it changes the result.** §4 no longer says equivariance forces tameness;
it says the tameness is a fact about which algebras occur, and that the realised cases sit
one orbit away from a germ that is not an orbifold at all. The headline was rewritten.

**"Cor. 2.21" does not exist.** The exact sequence the instrument's formula is read off is
**Corollary 2.22** — the one carrying the standard-sphere hypothesis. 2.21 is a *Theorem*
with a different sequence and no such hypothesis. Cited wrongly in six places, including
`ied_casimir.py` and the whole of §4.2 above, which is an argument *about that corollary's
hypothesis*. **Fixed** in all six, and the corollary is now a verified quotation
(`Q.COR222`). Note what this means: §1 of this file makes a centrepiece of having fixed
exactly this failure class by citing quotes instead of line numbers — and the remedy never
covered *numbered-result pointers*, which is where the error actually was.

**"12/12" is twelve one-bit agreements.** `dim K_g = dim 𝔤 × mult` with `mult ∈ {0,1}`, so
the four vanishing rows check `0 = 0` and the eight others check `dim 𝔤 = dim 𝔤`. The
numbers 8, 15, 24, 35 are forced arithmetic, not matched predictions. **Fixed**: §3 now says
so explicitly. Relatedly, the "published values" were credited to survey Thm 9.8, which
lists the five families and **states no dimension at all**; they follow from `ε(g) ≅ 𝔤` in
§9.3. Corrected, and that statement is now a verified quotation (`Q.EPSISG`).

**Theorem B's hypothesis was overstated.** The paper said `H` is *equivalent* to Nagy's
Conjecture 1.1. The conjecture is a three-part statement whose part (iii) says the nearby
metrics are Kähler–Einstein, so **Conjecture 1.1 ⇒ H**; the converse is asserted with no
argument, here or in the source. **Fixed**: `H` may be strictly weaker, which makes
Theorem B *easier* and the "three open questions are one" unification *weaker* — they share
a hypothesis, which is not the same as being one question.

**C7 was matching identifiers, not quotations.** With every PDF present and hash-verified,
the reader replaced the displayed text of `Q.THM613` with *"Every Einstein moduli germ in
every dimension is an orbifold, as the present author has shown"*, left the verified id in
place, and C7 said `ok`. An attribution-laundering machine. **Fixed**: C7 now normalises and
compares the displayed sentence against the fixture, and a mutation doing exactly this swap
is in the falsifier.

**`requirements.lock` asserted a grep result that the grep contradicts.** It said sympy is
"NOT imported by any script shipped here (verified by grepping …)"; four shipped scripts
import it. **Fixed** — and the shape of that error is worth naming: a claim that a command
was run, in a file whose purpose is to record what was run.

**The `404 s` anecdote was attached to the wrong script.** `reference/TIMINGS.json` records
`403.69 s` for the `E₆/F₄` entry control; the paper attributed it to the atlas sweep — in
the paragraph whose argument is that a wall-clock figure without a load average is not a
measurement. **Fixed**: the 404 is now labelled as an unshipped preparation measurement.
Also: `ru_maxrss` on `RUSAGE_CHILDREN` is a never-reset high-water mark, so nine of the ten
per-job RSS figures were the same number pretending to be ten measurements. The field is
gone.

**A control that can only get worse with effort.** `exp013`'s independence check is
`max|cos| < 0.999` over 50 random points. A maximum is monotone non-decreasing in the sample
size, so the control passes by being under-sampled: at n = 5000 it prints its own failure
string. Disclosed in §5 below; the underlying claim is probably still true, but this control
does not establish it.

**Smaller, fixed**: the paper's header claimed nothing numeric was typed into it, and the
numbers it was wrong about were exactly the unsourced ones (`650`, `2430` are now computed
here by the Weyl dimension formula with positive controls; the `su(3)` model ratios and the
27% are now labelled as quoted, not re-derived); the appendix claimed a file-size check that
does not exist and that the handle runs the falsifier, which it does only under `--falsify`;
`MANIFEST.json` said "66 of 82 experiment scripts" against LIMITS' "72", mixing two
different denominators, both wrong for the sentence they were in.

**What the reader could not break**, stated because a review that finds everything hollow is
not credible either: all five PDF hashes matched byte-for-byte and every quote/line pair
located exactly; every displayed quotation is verbatim correct, *including* the parts
extending past the fixture string that nothing verifies; the ledger's arithmetic is exact in
every table it appears in, with no fabricated number; C6's freezing of
`retracted_without_record = 10` is a real commitment device, since the ten missing reasons
cannot later be quietly invented without failing the author's own check; the `reference/`
freeze works; and the instrument's correction history — the TT term, and why the previous
runner was a false acquittal — is verifiable in the shipped code.

---

## §7 What a referee report changed

A long adversarial referee report arrived after §6 was written. Its verdict was *reject in
present form*. Nine of its findings were accepted after I checked them against the primary
sources myself, one was rejected, and one recommendation was declined. This section records all
eleven, because a report that is absorbed silently is indistinguishable from one that was
ignored.

### Accepted, and each one changed a theorem or a claim

1. **`Ẽ ≅ Z/±` was wrong.** `Z` is the Kuranishi germ *based at* `J₀`, and `−J₀` is not in any
   small neighbourhood of `J₀`, so `J ↦ −J` is not an involution of `Z` — it maps the germ at
   `J₀` to the germ at `−J₀`. Local injectivity is therefore *immediate*, not a task. The error
   was also internally visible: Lemma REV fixes the class `−2πc₁(J₀)`, which already picks the
   `J₀` side. **Fixed**: the theorem now says `Ẽ ≅ Z`, the `±` moved to the `Isom(g₀)` quotient
   where an antiholomorphic isometry acts as `J ↦ −f*J`, and Lemma INJ was rewritten.
2. **A leading-order cone is not the actual germ.** If the leading cone is `{0}` you do get
   rigidity. If it is a *ray* you get nothing: `y(y−x²)(y−2x²)=0` has leading part `y³`, so one
   line of tangent directions, and three actual branches — a wedge, not an orbifold. **Fixed**:
   Theorem A is restated as a statement about the leading cone, the atlas rows now read "leading
   cone: a single Weyl orbit; actual germ **undecided**" instead of "orbifold — computed here",
   and the figure takes its label from the data rather than promoting provenance into a verdict.
   This was the most consequential mislabel in the artifact.
3. **Lemma FC has a gap, not a sketch.** The ambient operator `F(u,J)` for non-integrable `J`
   was never constructed: `d` does not split as `∂+∂̄` off the integrable locus, so
   `i∂_J∂̄_J u` need be neither closed nor `(1,1)`, and "we only restrict to `Z` in the end"
   does not supply the open domain the IFT requires. **Fixed**: marked **GAP**, made Problem 1
   of Stage I, and named as the most serious defect in the lemma section. Two rounds of my own
   audit did not catch this.
4. **Stage II's order-four inference is false.** Finite jets do not determine an analytic germ
   (`y²` versus `y²−xᵐ`). And the arithmetic was wrong in my favour: Nagy writes that the
   order-three integrability condition "is expected to appear only after differentiating the
   Einstein to order 5" — I checked the sentence in the PDF. **Fixed**: reclassified as one more
   order of a formal comparison, with the three reasons it does not give `H` written out.
5. **Stage III's Murphy's law was not a corollary.** Two mismatches, both verified: my theorem
   gives a homeomorphism of *reduced* germs while Vakil's Murphy's law is scheme-theoretic
   (nilpotents, embedded components); and Vakil's higher-dimensional construction is his §5,
   literally titled *Deformations of products*, `S̃ × C₁ × … × C_{d−2}` — whose natural KE
   metric is a product, hence **reducible** holonomy, outside my theorem's hypothesis. **Fixed**:
   Stage III is now three problems (reducible holonomy, irreducible high-dimensional examples,
   scheme-level equivalence) rather than a corollary.
6. **Infinitesimal transversality is not used.** Reading my own assembly shows `dφ₀` being an
   isomorphism plays no role. **Fixed**: removed from Stage I, with a note that listing it was a
   failure to clean the dependency graph.
7. **Vakil's automorphism group is `(ℤ/p)³`, not `(ℤ/p)^k`** — verified at line 322 of the
   paper — and I was using `k` for both the group's rank and the smooth factor's dimension.
   **Fixed** both.
8. **"Up to smooth equivalence" was drifting into literal equality.** **Fixed**: statements now
   say the germ *has the singularity type represented by* a plane-union-line germ.
9. **The falsifier must count full `Isom(g)` orbits, not Weyl orbits** — the disconnected part
   can merge Weyl orbits through diagram automorphisms — **and** the orbits must belong to the
   first *realised* non-zero cone, not the first admissible one. **Fixed**, and Problem 12.11 is
   reclassified from finite task to project, because the classification leaves only three
   algebras and there is no unsearched zoo.

### Rejected

10. **"`K = Z ∩ B(0,r)` is not compact if `B` is open."** True as a general remark, and not
    applicable: the lemma as written uses the **closed** ball, and `H¹(Θ)` is
    finite-dimensional, so closed and bounded gives compact. No change.

### Declined

11. **"Split into two papers."** The referee is right that the manuscript has three identities.
    But the value of this object is the *elimination* — the argument that negative Kähler–Einstein
    is the only remaining door is what makes the dimension-four target worth attacking at all,
    and it exists only if the symmetric closure and the dimension-four candidate sit in the same
    document. Splitting would produce two papers each of which has lost its reason for existing.
    Kept as one, with the internal separation sharpened and the ledger demoted to an appendix.

### What the report confirmed

The case (2) correction is probably right, and the report sharpened it: BHMW Lemma 3.3 gives the
zero set as the `G`-orbit of the plane spanned by `(Λ,0)` and `(0,Λ)` for even `n`, not the
diagonal. It also confirmed the problem is real, the dimension-four route is short and strong
rather than fanciful, and the self-audit apparatus did catch genuine defects — while warning,
correctly, that aggregate audit counts are provenance and not proof. That warning is now the
first thing the ledger appendix says.

---

## Verdicts, three-valued

Where this artifact reports on a claim it uses **confirmed** / **overturned** /
**unverified**, and never folds *unverified* into *overturned*. The distinction is not
pedantry: the source repository has a retraction on record (`A.R3`) whose reason is exactly
this — a check was recorded as overturning a claim when the check itself was unfit, which
manufactures a false conviction the same way a weak check manufactures a false acquittal.
A cleared claim is never re-examined, so both directions are permanent.

---

## Where to go next

[The paper](paper/atlas.pdf) · [§11 the programme](paper/atlas.pdf#nameddest=sec:programme) ·
[README](README.md) · [RESULTS](RESULTS.md) · [LIMITS](LIMITS.md) ·
[RETRACTIONS](RETRACTIONS.md) · [the atlas as a table](ATLAS.md) ·
[computing c](COMPUTING_C.md) · [for a publisher](SEAL.md)
