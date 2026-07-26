# How to compute `c`, and what has to pass before you believe a value

The paper reduces `E₆/F₄` — the most dangerous cell in the atlas — to a dichotomy in one
real number:

```
κ₃(X) = c · ‖X‖² · X        c ≠ 0 ⇒ the germ is a point (rigid)
                            c = 0 ⇒ all 78 directions survive to fourth order
```

and then stops, because **`c` is not computed**. This file is the part of that gap that
*can* be handed over: the single operational definition of `c`, the normalisation it
depends on, the eight controls that must pass before any value is reported, and the
convention traps this project actually hit. It is the most transferable thing here, and
leaving it out of the first version of this artifact was the largest omission in it.

The published targets in §3 are checked by `checks/check_c_protocol.py`, which check C13
runs, so this document cannot drift away from the arithmetic it quotes.

---

## 1. The operational definition — one, not several

`ε(g) ≅ 𝔢₆` as an `E₆`-module, `dim 78` (re-derived: `reference/e6f4_entry_control.txt`).
Since `dim Hom_{E₆}(Sym³𝔢₆, 𝔢₆) = 1` (re-derived two ways:
`reference/e6_multiplicities.txt`), `κ₃` is forced up to one scalar. Define

```
c  :=  ⟨ κ₃(h,h,h), h ⟩ / ‖h‖⁴          for any h ∈ ε(g), h ≠ 0
```

Equivariance makes this independent of `h`. **That independence is a required check, not
an assumption** — see §4.5.

`‖·‖` is the L² norm induced by `g` on `Γ(Sym²TM)`. The identification `ε(g) ≅ 𝔢₆` is
normalised so the Killing form gives `C₂(adjoint) = 1` (verified to 2.7e-16 in
`scripts/e6_compact.py`).

**Pass condition, not optional.** The two routes to `c` — the *variational* one (the
quartic coefficient of the reduced Einstein–Hilbert functional) and the *operator* one
(Nagy's third-order equation) — must be shown to agree **symbolically**, with every factor
of −1, 3, 6, volume or Killing normalisation written out. A discrepancy is not "just a
convention" until the transformation between them is exhibited.

## 2. Why the solve is well posed

`S²(𝔢₆) = 1 ⊕ 650 ⊕ 2430` and the adjoint appears with multiplicity **zero** — computed in
`scripts/exp008_e6_multiplicity.py` by the Weyl dimension formula, with `78` and `27` as
positive controls (`reference/e6_multiplicities.txt`). So `(Δ_L − 2E)` is invertible on
everything `P²(h,h)` can reach and the `H₂` solve divides by the Casimir values on 1, 650
and 2430 — never by zero.

The structure is standard Lyapunov–Schmidt:

```
Ψ₄(h) = (1/4!)·S''''(h⁴) − ½·⟨ P²(h,h), (E'_g)⁻¹ P²(h,h) ⟩,      κ₃ = ∇Ψ₄
```

**What is missing is only the explicit `P³` formula.** It does not appear in the
literature. That is the whole of the remaining work for this cell.

## 3. The positive control, one order down — with exact targets

Before trusting the third-order machinery, the *same operator* must reproduce Koiso's `Ψ`
at second order. Hall–Schwahn–Semmelmann (arXiv:2412.08770) Cor. 5.14 gives it in closed
form as a rational function of `n`:

```
SU(n)/SO(n):    −(n+4)(7n² + 4n + 24) / [8(n+1)]
SU(2n)/Sp(n):   −(n−2)(7n² − 2n + 6)  / (2n−1)
```

| space | n | exact | decimal |
|---|---|---|---|
| SU(3)/SO(3) | 3 | −693/32 | −21.656250 |
| SU(4)/SO(4) | 4 | −152/5 | −30.400000 |
| SU(5)/SO(5) | 5 | −657/16 | −41.062500 |
| SU(6)/SO(6) | 6 | −375/7 | −53.571429 |
| SU(4)/Sp(2) | 2 | **0** | 0 |
| SU(6)/Sp(3) | 3 | −63/5 | −12.600000 |
| SU(8)/Sp(4) | 4 | −220/7 | −31.428571 |

Every row is recomputed from the two formulas by `checks/check_c_protocol.py`.

**Why this control is strong.** Matching a *rational function of `n` across several `n`* is
essentially impossible by accident. Agreeing with one number is weak evidence; agreeing
with a family is not.

**A free cross-check, already obtained.** The `sp(n)` coefficient carries a factor `(n−2)`
and so vanishes exactly at `n = 2`. That case is `SU(4)/Sp(2) ≅ S⁵`, for which this
project's own instrument independently computes `K_g = 0` — no IEDs at all, so `Ψ` must
vanish trivially. A published coefficient formula and a representation-theoretic
computation agree by entirely different routes. (See also the paper's [§6](paper/atlas.pdf#nameddest=sec:closure) caveat: `S⁵` is
the standard sphere, which is outside the hypothesis of the corollary the instrument's
formula comes from. The agreement is real; the licence for that particular row is not.)

## 4. The eight checks, all required

1. **Positive control one order down.** §3 above, using the *same* operator the third-order
   equation needs — not a reimplementation.
2. **Synthetic Lyapunov–Schmidt.** A finite-dimensional model with a hand-computable
   reduced quartic; the code must recover the Schur-complement term *and* its coefficient.
3. **Geometric zero control.** On a genuine Einstein family the obstruction must vanish.
   This tests that the machinery does not *manufacture* obstructions.
4. **Equivariance.** `⟨κ₃(Ad_g h), Ad_g h⟩ = ⟨κ₃(h), h⟩` for random `g ∈ E₆`.
5. **`h`-independence.** `c` constant over many random nonzero `h`.
6. **Basis independence.** `c` unchanged under a random change of basis of `𝔢₆`.
7. **Channel decomposition.** Report `c = c_direct + c₁ + c₆₅₀ + c₂₄₃₀` using the isotypic
   split of `S²(𝔢₆)`. If `c = 0`, this says *which* mechanism produced the zero — and a zero
   whose mechanism is unknown is not a result.
8. **Certification.** High precision → interval arithmetic excluding 0 → rational or
   algebraic reconstruction. **A float is not a theorem.** `c = 0` in particular is a
   measured zero, and a measured zero from an instrument never shown to return non-zero is
   not a measurement (this artifact's check C10 exists for that reason).

## 5. Convention traps this project actually hit

Recorded because each one cost real time, and none is obvious from the outside.

- **`tr(X³)` is purely imaginary for skew-Hermitian `X`.** The real cubic invariant is
  `q₃ = Im tr(X³)`, and `∇q₃ ∝ traceless(i·X²)` — *not* `traceless(X²)`, which is Hermitian
  and therefore not in `su(n)` at all.
- **A Chevalley basis over ℝ gives the *split* form.** The compact form needs Weyl's unitary
  trick. **Only the Killing-definiteness check catches this**: Jacobi, the dimension count,
  the root count and the involution's 52/26 splitting all pass happily on `𝔢₆₍₆₎`. Using the
  split form would falsify the entire `κ₃` dichotomy, because a null cone exists there and
  `‖X‖² > 0` is exactly what the argument turns on.
- **`np.einsum` with five indices and no `optimize=True`** is evaluated naively at `dim⁵`
  and hangs.
- **Verify `dim Hom` with a spectral *gap*, not an absolute threshold.** The gaps here are
  `10¹⁴`–`10¹⁵`; a fixed tolerance is meaningless at that scale.

## 6. The other four scalars

The same reduction applies to the rest of the five families, so the survey's remark that
integrability to third order "is currently unclear" for all of them becomes the question of
whether a handful of specific real numbers vanish. **None is computed.**

And the count is not five. Case (2) — `SU(n)` as a group, `𝔤 = su(n) ⊕ su(n)` — carries a
**pair** `(a, b)`, not a scalar: the cubic invariants are `p₃(X)` and `p₃(Y)`, the inversion
isometry forces equal coefficients, and `Q = V × V` is a two-parameter family. See
`reference/case2_pair_not_scalar.txt`. That computation **disagrees with the survey's
Thm 9.11(i)**, which describes case (2)'s `Q` as the diagonal image, and agrees with BHMW
Lemma 3.3. A disagreement with a published survey is exactly the kind of claim that needs a
referee rather than a reader, and it is flagged here as unresolved, not as a correction.

So: four scalars and one pair, and isolation in case (2) turns on whether `b = −a`, which
is also not measured.

---

## Where to go next

[The paper](paper/atlas.pdf) · [§11 the programme](paper/atlas.pdf#nameddest=sec:programme) ·
[README](README.md) · [RESULTS](RESULTS.md) · [LIMITS](LIMITS.md) ·
[RETRACTIONS](RETRACTIONS.md) · [the atlas as a table](ATLAS.md) ·
[computing c](COMPUTING_C.md) · [for a publisher](SEAL.md)
