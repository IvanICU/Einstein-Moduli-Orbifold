# The problem, and why it was attacked this way

The same chain as [§2 of the paper](paper/atlas.pdf#nameddest=sec:why), in markdown, for reading in a terminal. Reconstructed from
the project's own recorded decision tree and experiment log rather than written backwards from
the results — which is why it includes the moves that turned out to be wrong.

---

## I · Why these metrics

### 1. "Which metric is the best one?"

Give a smooth manifold and no further structure. Is there a canonical Riemannian metric on it?

- **Constant sectional curvature is too strong.** It forces `M` to be a quotient of a round
  sphere, Euclidean space or hyperbolic space, and the question dies.
- **Constant scalar curvature is too weak.** Since the resolution of the Yamabe problem, *every*
  metric is conformal to one.
- **Einstein, `Ric_g = E·g`, sits between them.** The survey calls it exactly that — a *sweet
  spot*.

And independently of that argument: the Einstein–Hilbert action `S(g) = ∫ scal_g vol_g` is the
**simplest curvature functional you can write** on a general Riemannian manifold, and Hilbert
showed in 1915 that restricting it to metrics of fixed total volume makes its critical points
*precisely* the metrics with `Ric_g = E·g`.

So Einstein metrics are not a convenient class somebody chose. **They are what the simplest
question produces.**

### 2. Two identities — and the second is why this matters beyond moduli theory

An Einstein metric is a critical point of `S`. It is *also*, up to rescaling, a **fixed point of
the Ricci flow**, and `S`-stability is closely tied to the flow's dynamical behaviour near it.

So "the space of all Einstein metrics on `M`" is not only a moduli space. **It is the
fixed-point set of a flow.** Asking what it looks like locally is asking what the flow looks
like near its fixed points; a moduli space with a bad singularity is a flow with a bad
fixed-point structure.

### 3. Globally hopeless, locally not

"The solution space of the Einstein equation is generally not well understood" — the survey's
own words. Existence on a given manifold is itself open. What *can* be asked is local: near a
metric already known to be Einstein, what does the solution set look like? **Tractability is
the whole reason for choosing this question.**

---

## II · What shape the local question has

### 4. The precedents set the expectation

| case | its moduli space | what that bought |
|---|---|---|
| surfaces, constant curvature | Teichmüller space (metrics modulo *isotopy-trivial* diffeomorphisms) — a smooth ball; the further quotient by the mapping class group is the moduli orbifold | the most useful object in the subject |
| Calabi–Yau | **complex-structure** deformations unobstructed (Bogomolov–Tian–Todorov). The *Einstein* statement is a different theorem — Goto/Nordström, the special-holonomy row of the atlas | it is what makes mirror symmetry usable |

In both cases, a moduli space being **nice** is what turned a definition into a theory. The
question is whether that niceness survives into the general Einstein case, where there is no
complex structure and no special holonomy to lean on.

### 5. Kuranishi, and what "orbifold" is really asking

Locally the infinite-dimensional problem collapses: the moduli germ is `κ_g⁻¹(0)/Isom(g)`, with
`κ_g` a finite-dimensional obstruction map on the space `ε(g)` of infinitesimal Einstein
deformations.

Now `Isom(g)/Isom⁰(g)` is finite and **always** acts, so a finite-group quotient is unavoidable
— and a manifold quotiented by a finite group is an orbifold. The orbifold conjecture therefore
says: **that unavoidable quotient is the only source of singularity there is.**

> Stated as a question about the equation rather than about the space:
> **is the nonlinearity of `Ric_g = E·g` transparent?** Does the Einstein condition manufacture
> pathology of its own, or does it only ever inherit what the symmetry group puts there?

---

## III · How it was attacked, including the wrong turns

### 6. The conjecture is a ladder, and the rungs are mechanisms

The project's decision tree opens with three nested statements, not one:

| | statement | role |
|---|---|---|
| **L1** | the moduli space is locally an orbifold | the observable consequence |
| **L2** | all local singularities arise from finite isometry group actions | the geometric content |
| **L3** | every Einstein Kuranishi map admits a moment-map or finite-group normal form | the mechanism |

Attacking the ladder rather than the top rung is what makes the question decomposable: go after
the **mechanism** where it is computable, and after the **consequence** where it is falsifiable.

### 7. Proving and breaking cost different amounts — and that fixes the shape of the work

To prove L1 you must cover every regime. To break it you need one germ. The strategy is
therefore not symmetric and should not be:

> **Close the tame regimes cheaply, to find out where a counterexample would have to live, and
> then go there.**

The atlas is not a collection. It is an **elimination**, and its value is in the cell it leaves
standing.

### 8. Symmetric spaces first, because they are the only place `κ` can be computed

On a compact symmetric space with `ε(g) ≅ 𝔤`, equivariance plus Kostant's theorem hands over
the shape of the whole Kuranishi map for free:

```
κ_d(X) = Σ_i f_i(p(X)) · ∇p_i(X)
```

Nowhere else is `κ` accessible at all. And if L1 were going to fail somewhere structured, this
is where you would expect it. Two of the recorded decisions are exactly this: *is the IED
condition a pure Casimir degeneracy?* and *is `κ` the gradient of an invariant?*

### 9. Three collisions, which belong in the chain rather than in a footnote

- **"Is the IED criterion exactly Casimir degeneracy?" → recorded answer: no.** That *no* is
  where the transverse-traceless correction in the multiplicity formula comes from. The
  instrument exists because a hypothesis failed.
- **A literature pass found that three results from a single working session were already
  published**, and two planned experiments were retired as solved decades ago. That is what
  right-sized the contribution.
- **The instrument's first control set reported "5/5 passed"** while omitting the one type on
  which the method could fail. That is why every control set here is now checked for whether it
  *spans the axis of failure*, not for how many rows it has.

### 10. What the elimination left — and the crack in it

| regime | why it is tame |
|---|---|
| special holonomy | infinitesimal deformations of a torsion-free `G`-structure are always integrable |
| quaternion-Kähler, `E<0` | strictly stable, so `ε(g) = 0` — nothing to obstruct |
| symmetric / homogeneous | the **leading** cone is a point or one Weyl orbit ([§6](paper/atlas.pdf#nameddest=sec:closure)) — which settles the actual germ **only** in the `{0}` case |
| `E>0` homogeneous | conjectured rigid |

**That leaves negative Kähler–Einstein, and nothing else.**

But the symmetric case is narrower than it looked, in two ways. The result is about the
**leading** cone, and outside the `{0}` case that does not decide the actual germ — distinct
branches can share one tangent ray. And the single-orbit *count* is not forced by equivariance:
the `D₄` probe returns **two** `W(D₄)` orbits, which is still a line, one short of a germ that
would not be an orbifold at all.

### 11. Why the remaining door is the right one: import the pathology, don't build it

On a negative Kähler–Einstein manifold, Koiso's identification makes the Einstein deformation
space **equal** to the complex one, `ε(g) ≅ H¹(Θ)`. And complex deformation theory has
something Riemannian geometry does not: **Murphy's law** — a theorem that arbitrary
singularities are realised.

So you do not have to construct a bad Einstein germ. You construct a bad **complex** germ,
which somebody already did, and transport it. The survey even supplies the transport, in its
Theorem 6.13 — and applies it itself, to Horikawa's example, whose obstruction is a single
second-order equation and hence a hypersurface: **equidimensional, and perfectly
orbifold-compatible.**

> **The entire contribution is to put a *non-equidimensional* germ through the survey's own
> mechanism**, because non-equidimensionality is topological and therefore survives both the
> homeomorphism and the finite quotient.

What blocks it is `H`. That is where the construction stops, and §6–§7 of the paper say so at
length.

---

## What would move any of this

Five next steps, ranked by what a result would change rather than by ease, are [§11 of the paper](paper/atlas.pdf#nameddest=sec:programme).
The short version: **compute `c`** (bounded, and it settles a cell outright); **settle case (2)**,
where the count is a pair and a published statement is in dispute; **widen the `D₄` probe** until
it breaks or stops breaking, which is the cheapest available shot at falsifying this paper's own
positive result; **write the four sketched lemmas out for a referee**; and **attack `H`** from the
finite-order direction rather than the dimension-four one.

And what would falsify the programme: three orbits in a *realised* algebra kills §4; a failure
of the germ equivalence kills Theorem A. Neither is out of reach, and the first is cheap.

---

## Where to go next

[The paper](paper/atlas.pdf) · [§11 the programme](paper/atlas.pdf#nameddest=sec:programme) ·
[README](README.md) · [RESULTS](RESULTS.md) · [LIMITS](LIMITS.md) ·
[RETRACTIONS](RETRACTIONS.md) · [the atlas as a table](ATLAS.md) ·
[computing c](COMPUTING_C.md) · [for a publisher](SEAL.md)
