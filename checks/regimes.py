"""The atlas proper: one row per regime in which the orbifold question has been settled.

This table exists ONCE, here, and is rendered into both `paper/generated/regime_table.tex`
and `ATLAS.md` by `checks/render_paper_data.py`.  A table that exists twice is a table that
will eventually disagree with itself, and this artifact's whole claim about bookkeeping
would be worth nothing if its headline table were the exception.

Each row carries LaTeX and Markdown forms of the two prose columns.  They say the same
thing; only the notation differs.  `{AGREE}` and `{CASES}` in the Markdown forms are filled
from the measured instrument agreement, so that number cannot go stale either.

The last field is the one that matters: `established_by` says, for each regime, whether this
artifact computed the result or is repeating someone else's.  Two rows are ours.
"""

REGIMES = [
    dict(
        regime_tex=r"special holonomy: $SU(m)$, $Sp(m)$, $G_2$, $\mathrm{Spin}(7)$",
        regime_md="special holonomy: SU(m), Sp(m), G₂, Spin(7)",
        verdict_tex="yes",
        verdict_md="yes",
        mechanism_tex=(r"infinitesimal deformations of a torsion-free $G$-structure are "
                       r"always integrable, so the moduli space is a manifold and ``the "
                       r"connected component of $g$ in $\mathcal E$ is an orbifold, as "
                       r"$\mathcal D/\mathcal D^0$ is finite''"),
        mechanism_md=("infinitesimal deformations of a torsion-free G-structure are always "
                      "integrable, so the moduli space is a manifold and “the connected "
                      "component of g in E is an orbifold, as D/D⁰ is finite”"),
        by_tex=r"Goto, Nordstr\"om, via \cite{survey}; \qref{Q.SPECIALHOL}. Not checked here",
        by_md="Goto, Nordström, via the survey (`Q.SPECIALHOL`). Not checked here",
    ),
    dict(
        regime_tex=r"quaternion-K\"ahler, $E<0$",
        regime_md="quaternion-Kähler, E < 0",
        verdict_tex="yes, vacuously",
        verdict_md="yes, vacuously",
        mechanism_tex=(r"``every (compact or noncompact) quaternion-K\"ahler manifold of "
                       r"negative scalar curvature is strictly stable'' --- so $\eps(g)=0$ "
                       r"and there is nothing to obstruct"),
        mechanism_md=("“every (compact or noncompact) quaternion-Kähler manifold of negative "
                      "scalar curvature is strictly stable” — so ε(g) = 0 and there is "
                      "nothing to obstruct"),
        by_tex=r"\cite[Thm.~7.1]{survey}; \qref{Q.QKSTABLE}. Not checked here",
        by_md="survey Thm 7.1 (`Q.QKSTABLE`). Not checked here",
    ),
    dict(
        regime_tex=r"symmetric, $\gfrak=\mathfrak{su}(m)$: families (1),(3),(5)",
        regime_md="symmetric, 𝔤 = su(m): families (1),(3),(5)",
        verdict_tex=r"leading cone: a single Weyl orbit of rays",
        verdict_md="leading cone: a single Weyl orbit of rays",
        mechanism_tex=(r"Kostant's freeness plus the leading-order lemma. \textbf{This does "
                       r"not decide the actual germ}: several branches can share one tangent "
                       r"ray (\S\ref{sec:closure})"),
        mechanism_md=("Kostant's freeness plus the leading-order lemma. **This does not decide "
                      "the actual germ**: several branches can share one tangent ray"),
        by_tex=r"\textbf{computed here} (leading order only); actual germ \textbf{undecided}",
        by_md="**computed here** (leading order only); actual germ **undecided**",
    ),
    dict(
        regime_tex=r"symmetric, family (2): $\gfrak=\mathfrak{su}(n)\oplus\mathfrak{su}(n)$",
        regime_md="symmetric, family (2): 𝔤 = su(n) ⊕ su(n)",
        verdict_tex="not computed",
        verdict_md="not computed",
        mechanism_tex=(r"$Q=V\times V$, so the leading coefficient is a \emph{pair} and the "
                       r"one-dimensional argument does not apply. A published statement is in "
                       r"dispute here (\S\ref{sec:e6})"),
        mechanism_md=("Q = V × V, so the leading coefficient is a *pair* and the "
                      "one-dimensional argument does not apply; a published statement is in dispute"),
        by_tex=r"\textbf{not covered by anything here}",
        by_md="**not covered by anything here**",
    ),
    dict(
        regime_tex=r"$E_6/F_4$ in particular",
        regime_md="E₆/F₄ in particular",
        verdict_tex=r"a point \emph{if} $c\neq0$; open if $c=0$",
        verdict_md="a point *if* c ≠ 0; open if c = 0",
        mechanism_tex=(r"$\kappa_2\equiv0$ and $\dim\Hom_{E_6}(\mathrm{Sym}^3\mathfrak e_6,"
                       r"\mathfrak e_6)=1$ force $\kappa_3=c\lVert X\rVert^2X$. Leading cone "
                       r"$\{0\}$ \emph{does} give actual rigidity --- but only if $c\neq0$, "
                       r"and $c$ is not computed"),
        mechanism_md=("κ₂ ≡ 0 and dim Hom(Sym³𝔢₆, 𝔢₆) = 1 force κ₃ = c‖X‖²X. A leading cone "
                      "of {0} *does* give actual rigidity — but only if c ≠ 0, and c is not computed"),
        by_tex=r"\textbf{computed here}, two routes. \textbf{$c$ is not computed}",
        by_md="**computed here**, two routes. **c is not computed**",
    ),
    dict(
        regime_tex=r"$E>0$ homogeneous, in general",
        regime_md="E > 0 homogeneous, in general",
        verdict_tex=r"\textbf{conjecture only}",
        verdict_md="**conjecture only**",
        mechanism_tex="conjectured rigid",
        mechanism_md="conjectured rigid",
        by_tex="survey conjecture. Not checked here",
        by_md="survey conjecture. Not checked here",
    ),
    dict(
        regime_tex=r"negative K\"ahler--Einstein, real dimension 4",
        regime_md="negative Kähler–Einstein, real dimension 4",
        verdict_tex=r"\textbf{candidate: no}",
        verdict_md="**candidate: no**",
        mechanism_tex=(r"$\Emod_{g_0}\cong\Def(\widetilde S)_{\mathrm{red}}$, whose singularity "
                       r"type has branches of different dimension, so the local dimension is "
                       r"not constant and no homeomorphism can repair it (\S\ref{sec:dim4})"),
        mechanism_md=("the Einstein premoduli germ is homeomorphic to Def(S̃)_red, which is "
                      "non-equidimensional, so the local dimension is not constant and no "
                      "homeomorphism can repair it"),
        by_tex=r"\textbf{candidate.} One step is an unfilled gap; never refereed",
        by_md="**candidate.** One step is an unfilled gap; never refereed",
    ),
    dict(
        regime_tex=r"negative K\"ahler--Einstein, $\dim\neq 4$",
        regime_md="negative Kähler–Einstein, dim ≠ 4",
        verdict_tex="open",
        verdict_md="open",
        mechanism_tex=(r"the same argument runs, conditional on $H$; and $H$ is Conjecture "
                       r"1.1 of \cite{nagy}, open above dimension four (\S\ref{sec:dim4})"),
        mechanism_md=("the same argument runs, conditional on H; and H is Conjecture 1.1 of "
                      "arXiv:2606.04501, open above dimension four"),
        by_tex="cited and argued here; not settled",
        by_md="cited and argued here; not settled",
    ),
]

# Every regime whose `by` field claims this artifact computed it.  Asserted by check C9 so
# the count in the paper's closing sentence cannot drift away from the table.
COMPUTED_HERE = sum(1 for r in REGIMES if "computed here" in r["by_md"])
