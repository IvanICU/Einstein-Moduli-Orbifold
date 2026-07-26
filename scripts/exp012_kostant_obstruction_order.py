"""
EXP-012 — the obstruction order of an Einstein metric with eps(g) = g, from the
INVARIANT DEGREES ALONE.  No geometry, no numerics, no Delta_L, no integrals.
==============================================================================

WHY THIS IS THE RIGHT INSTRUMENT.  EXP-011 showed that levels 4-6 of the
representation ladder depend on K_g = eps(g) only through its G-MODULE structure.
For every space in Koiso's list the module is the ADJOINT: eps(g) = g.  So the
whole tower of allowed obstruction jets is

        Mor_G(g, g)  =  the module of G-equivariant polynomial maps g -> g,

and KOSTANT (1963) computed it once and for all:

    Mor_G(g,g) is a FREE module of rank r = rank(g) over the invariant ring
    C[g]^G, with basis  grad p_1, ..., grad p_r,  where p_i are the Chevalley
    generators, of degrees d_1 <= ... <= d_r.  deg(grad p_i) = d_i - 1.

Therefore, with no further input,

    dim Hom_G(Sym^d g, g) = #{ (a_1..a_r, i) : sum_j a_j d_j + (d_i - 1) = d }.

The FIRST d with a nonzero count is the first order at which an obstruction is
even ALLOWED to exist.  If that count is 1, the obstruction is unique up to
scale and its FORM is forced -- which is how the E_6/F_4 answer falls out below.

*** THE KEY ROBUSTNESS POINT ***
This argument uses ONLY G-EQUIVARIANCE of the Kuranishi map, which is
unconditional (Isom(g) acts on the moduli germ).  It does NOT use the contested
claim that the full Kuranishi map is the gradient of a single invariant function
-- that claim is proven in the literature only for the LEADING term (HSS Prop 4.2:
kappa_2 = grad Psi).  So every conclusion here survives even if the gradient
property fails at higher order.  Where a conclusion happens to need the gradient
property it is marked [NEEDS-GRAD].

POSITIVE CONTROLS on the degree tables themselves (P5 -- a table typed from memory
is not evidence).  For every simple g, two identities must hold EXACTLY:
    sum_i (2 d_i - 1) = dim g          (Coxeter / exponent identity)
    prod_i d_i        = |W|            (order of the Weyl group)
Both are checked before any answer is printed.  A mistyped degree breaks them.
"""
from itertools import product as iproduct

# degrees d_i of the Chevalley generators; exponents are d_i - 1
DEGREES = {
    "A_r = su(r+1)": None,     # filled per rank below
    "B_r = so(2r+1)": None,
    "C_r = sp(r)": None,
    "D_r = so(2r)": None,
}
EXCEPTIONAL = {
    "G_2": ([2, 6], 14, 12),
    "F_4": ([2, 6, 8, 12], 52, 1152),
    "E_6": ([2, 5, 6, 8, 9, 12], 78, 51840),
    "E_7": ([2, 6, 8, 10, 12, 14, 18], 133, 2903040),
    "E_8": ([2, 8, 12, 14, 18, 20, 24, 30], 248, 696729600),
}

def classical(series, r):
    if series == "A":
        return list(range(2, r + 2)), r * (r + 2), fact(r + 1)
    if series == "B":
        return [2 * i for i in range(1, r + 1)], r * (2 * r + 1), 2 ** r * fact(r)
    if series == "C":
        return [2 * i for i in range(1, r + 1)], r * (2 * r + 1), 2 ** r * fact(r)
    if series == "D":
        return sorted([2 * i for i in range(1, r)] + [r]), r * (2 * r - 1), \
               2 ** (r - 1) * fact(r)
    raise ValueError(series)

def fact(n):
    f = 1
    for i in range(2, n + 1):
        f *= i
    return f

def controls(degs, dimg, weyl):
    return (sum(2 * d - 1 for d in degs) == dimg, prod(degs) == weyl)

def prod(xs):
    p = 1
    for x in xs:
        p *= x
    return p

def equivariant_dim(degs, d):
    """dim Hom_G(Sym^d g, g) via Kostant."""
    r = len(degs)
    caps = [d // dj + 1 for dj in degs]
    n = 0
    for a in iproduct(*[range(c) for c in caps]):
        s = sum(ai * dj for ai, dj in zip(a, degs))
        for i, di in enumerate(degs):
            if s + di - 1 == d:
                n += 1
    return n

def equivariant_basis(degs, d, names):
    """the explicit monomials p^a * grad p_i realising each dimension."""
    r = len(degs)
    caps = [d // dj + 1 for dj in degs]
    out = []
    for a in iproduct(*[range(c) for c in caps]):
        s = sum(ai * dj for ai, dj in zip(a, degs))
        for i, di in enumerate(degs):
            if s + di - 1 == d:
                mon = "".join(f"{names[j]}" + (f"^{a[j]}" if a[j] > 1 else "")
                              for j in range(r) if a[j])
                out.append((mon + "*" if mon else "") + f"grad {names[i]}")
    return out

def first_nonzero(degs, dmax=12):
    for d in range(2, dmax + 1):
        if equivariant_dim(degs, d):
            return d
    return None


if __name__ == "__main__":
    print("=" * 92)
    print("EXP-012 -- obstruction order from invariant degrees alone (Kostant 1963)")
    print("=" * 92)

    table = []
    for r in range(2, 9):
        for s in "ABCD":
            if s == "D" and r < 4:
                continue
            if s in "BC" and r < 2:
                continue
            degs, dimg, weyl = classical(s, r)
            table.append((f"{s}_{r}", degs, dimg, weyl))
    for k, (degs, dimg, weyl) in EXCEPTIONAL.items():
        table.append((k, degs, dimg, weyl))

    print("\n  CONTROLS on the degree tables (must ALL pass before any answer is read)")
    bad = 0
    for name, degs, dimg, weyl in table:
        c1, c2 = controls(degs, dimg, weyl)
        if not (c1 and c2):
            bad += 1
            print(f"    {name:8s} degrees {degs}  sum(2d-1)={sum(2*d-1 for d in degs)}"
                  f" vs dim {dimg} {'ok' if c1 else 'FAIL'};  prod={prod(degs)}"
                  f" vs |W| {weyl} {'ok' if c2 else 'FAIL'}")
    print(f"    {len(table)} simple algebras checked, {bad} failures"
          f"   {'ALL PASS' if bad == 0 else 'ABORT'}")
    if bad:
        raise SystemExit(1)

    print("\n  dim Hom_G(Sym^d g, g)  for d = 2..7,  and the FIRST allowed obstruction")
    print(f"  {'g':8s} {'degrees':30s} " + " ".join(f"d={d}" for d in range(2, 8))
          + "   first")
    for name, degs, dimg, weyl in table:
        cnts = [equivariant_dim(degs, d) for d in range(2, 8)]
        f = first_nonzero(degs)
        print(f"  {name:8s} {str(degs):30s} " + " ".join(f"{c:3d}" for c in cnts)
              + f"   {f}")

    print("\n" + "-" * 92)
    print("  THE TESTBEDS")
    print("-" * 92)
    NAMES = {"A_2": ["p2", "p3"], "A_3": ["p2", "p3", "p4"],
             "A_4": ["p2", "p3", "p4", "p5"],
             "E_6": ["p2", "p5", "p6", "p8", "p9", "p12"]}
    for g, geo in [("A_2", "SU(3)/SO(3)  and  SU(3)/T^2   [both have eps(g)=su(3)]"),
                   ("A_3", "SU(4)/SO(4),  SU(4)/Sp(2)"),
                   ("A_4", "SU(5)/SO(5)"),
                   ("E_6", "E_6/F_4")]:
        degs = dict((n, d) for n, d, _, _ in table)[g]
        print(f"\n  {g}   {geo}")
        for d in (2, 3, 4):
            b = equivariant_basis(degs, d, NAMES[g])
            print(f"    kappa_{d}  dim {len(b)}   " +
                  ("basis: " + ", ".join(b) if b else "IDENTICALLY ZERO"))

    print("\n" + "=" * 92)
    print("  CONSEQUENCE FOR E_6/F_4  (uses equivariance ONLY, not the gradient claim)")
    print("=" * 92)
    print("""
    kappa_2 : the space of allowed quadratic equivariants is 0-DIMENSIONAL.
              => kappa_2 = 0 identically.  Not "computed to be small" -- FORCED.
              Reason: E_6 has no invariant of degree 3 (degrees are 2,5,6,8,9,12).

    kappa_3 : the space is 1-DIMENSIONAL, spanned by p2 * grad p2.
              With p2 = the (negative-definite) Killing form and grad p2(X) ∝ X,
              => kappa_3(X) = c * ||X||^2 * X   for a single unknown scalar c.
              The FORM is forced; only the scalar is geometry.

    On a COMPACT real form ||X||^2 > 0 for every X != 0.  Hence

        c != 0  =>  kappa_3(X) = 0  <=>  X = 0
                =>  the Kuranishi zero set is {0} near the origin
                =>  E_6/F_4 is RIGID, germ = a point, trivially an orbifold.

        c == 0  =>  kappa_4 = 0 too (dim 0 at d=4 is FALSE -- see table: dim 1,
                    spanned by grad p5), so the next obstruction is grad p5.

    STATUS OF c: not yet computed.  It is a single real number and it decides
    the case.  This replaces "compute the whole third-order Kuranishi map on a
    78-dimensional space" with "compute one scalar" -- the equivariance has
    already done all the work that representation theory can do.
""")
