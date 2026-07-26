"""Render the atlas figure to paper/generated/atlas_map.pdf.  AUTHOR STEP.

A paper whose subject is a MAP had no diagram in it.  This draws one, and draws it from
`checks/regimes.py` -- the same data the regime table and ATLAS.md come from -- so the
picture cannot say anything the table does not.

WHY A COMMITTED PDF RATHER THAN TikZ.  The figure is generated here and the resulting PDF
is committed, so the paper needs only `graphicx`, which every TeX installation has.  A TikZ
figure would be prettier and would make the paper UNBUILDABLE for a reader whose TeX is
minimal -- this machine's own TeX has no TikZ, no pict2e and no xcolor, which is exactly
the situation a stranger might be in.  Author-side dependency: matplotlib (see
requirements.lock).  Reader-side dependency: none.  `./verify.sh` never calls this.

The figure carries one thing the table cannot: the SHAPE of the germ in each case, and how
narrow the margin is.  Two Weyl orbits is a line and still an orbifold; three is a wedge and
is not.  The computed cases sit at one; the probe sits at two.

Usage:  python3 checks/render_figure.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
import numpy as np                                    # noqa: E402
from matplotlib.patches import FancyBboxPatch         # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checks"))
from regimes import REGIMES                           # noqa: E402

OUT = ROOT / "paper" / "generated" / "atlas_map.pdf"

INK, GREY, RULE = "#111111", "#7a7a7a", "#cccccc"
OURS, CITED, OPEN_, BAD = "#dfe8f5", "#f4f4f4", "#fbeedd", "#f6e2e2"
RED = "#8c2f2f"

matplotlib.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "pdf.fonttype": 42,
})

LABEL = {
    "special holonomy: SU(m), Sp(m), G₂, Spin(7)":
        r"special holonomy: $SU(m)$, $Sp(m)$, $G_2$, $\mathrm{Spin}(7)$",
    "quaternion-Kähler, E < 0": r"quaternion-Kähler, $E<0$",
    "symmetric, 𝔤 = su(m): families (1),(3),(5)":
        r"symmetric, $\mathfrak{g}=\mathfrak{su}(m)$: families (1),(3),(5)",
    "symmetric, family (2): 𝔤 = su(n) ⊕ su(n)":
        r"symmetric, family (2): $\mathfrak{g}=\mathfrak{su}(n)\oplus\mathfrak{su}(n)$",
    "E₆/F₄ in particular": r"$E_6/F_4$ in particular",
    "E > 0 homogeneous, in general": r"$E>0$ homogeneous, in general",
    "negative Kähler–Einstein, real dimension 4":
        r"negative Kähler–Einstein, real dimension 4",
    "negative Kähler–Einstein, dim ≠ 4": r"negative Kähler–Einstein, $\dim\neq4$",
}


def style(r):
    """The verdict shown is the regime's OWN verdict field, never a promotion of it.

    An earlier version of this function printed "orbifold - computed here" for any row whose
    provenance said "computed here", which silently upgraded a leading-order cone into a
    verdict about the actual germ.  The label now comes from the data.
    """
    by, v = r["by_md"], r["verdict_md"]
    label = v.replace("**", "")
    if "NOT an orbifold" in v or "candidate: no" in v:
        return BAD, "candidate: NOT an orbifold", RED, True
    if "not computed" in v or "not covered" in by:
        return BAD, label, RED, False
    if v.startswith("open") or "conjecture" in v or "if" in v or "undecided" in by:
        return OPEN_, label, INK, "computed here" in by
    if "computed here" in by:
        return OURS, label, INK, True
    return CITED, label + " (cited)", GREY, False


def main() -> int:
    fig = plt.figure(figsize=(6.9, 6.4))
    ax = fig.add_axes([0.0, 0.40, 1.0, 0.58]); ax.axis("off")
    bx = fig.add_axes([0.0, 0.00, 1.0, 0.36]); bx.axis("off")

    n = len(REGIMES)
    ax.set_xlim(0, 100); ax.set_ylim(-0.95, n + 0.95)
    ax.text(0, n + 0.45, "Where the orbifold question stands, by regime",
            fontsize=10.5, weight="bold", color=INK)

    for i, r in enumerate(REGIMES):
        y = n - 1 - i
        fill, verdict, vcol, ours = style(r)
        ax.add_patch(FancyBboxPatch((0, y + 0.08), 100, 0.84,
                                    boxstyle="round,pad=0,rounding_size=0.12",
                                    linewidth=0.6, edgecolor=RULE, facecolor=fill))
        ax.text(1.4, y + 0.5, LABEL.get(r["regime_md"], r["regime_md"]),
                fontsize=8.4, va="center", color=INK)
        ax.text(98.6, y + 0.5, verdict, fontsize=8.0, va="center", ha="right",
                color=vcol, weight="bold" if ours else "normal")
    ax.text(0, -0.62,
            "shaded blue: computed in this artifact    ·    plain: published work, "
            "repeated here without independent check",
            fontsize=7.2, color=GREY)

    bx.set_xlim(0, 100); bx.set_ylim(-2.7, 3.2)
    bx.text(0, 2.5, "The certificate is the number of Weyl orbits — and the margin is one",
            fontsize=10.5, weight="bold", color=INK)

    panels = [
        (12.5, [], "0 orbits", "a point", OURS, INK, "—"),
        (37.5, [0], "1 orbit", "a ray,  R/±", OURS, INK,
         r"$\mathfrak{su}(m)$,  $E_6$"),
        (62.5, [0, 180], "2 orbits", "a line,  R", OPEN_, INK,
         r"the $D_4$ probe"),
        (87.5, [90, 210, 330], r"$\geq$ 3 orbits", "a wedge — not Rᵐ/Γ",
         BAD, RED, "nothing here"),
    ]
    for cx, angles, title, sub, fill, col, who in panels:
        bx.add_patch(FancyBboxPatch((cx - 11.2, -2.15), 22.4, 3.8,
                                    boxstyle="round,pad=0,rounding_size=0.3",
                                    linewidth=0.6, edgecolor=RULE, facecolor=fill))
        for a in angles:
            th = np.deg2rad(a)
            bx.plot([cx, cx + 8.6 * np.cos(th)], [0.45, 0.45 + 0.95 * np.sin(th)],
                    color=col, lw=1.7, solid_capstyle="round", zorder=3)
        bx.plot([cx], [0.45], "o", ms=4.2, color=col, zorder=4)
        bx.text(cx, -1.05, title, fontsize=8.6, ha="center", color=INK, weight="bold")
        bx.text(cx, -1.78, sub, fontsize=7.6, ha="center", color=col)
        bx.text(cx, 2.25, who, fontsize=7.6, ha="center", color=GREY)

    bx.annotate("", xy=(58.0, 1.62), xytext=(42.0, 1.62),
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color=GREY,
                                shrinkA=0, shrinkB=0))
    bx.text(50.0, 1.74, "one orbit", fontsize=7.0, ha="center", color=GREY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", pad_inches=0.02)
    print(f"wrote {OUT.relative_to(ROOT)}  ({n} regimes, from checks/regimes.py)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
