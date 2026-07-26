"""
EXP-014 — CAN THE eps(g) = g CLASS PRODUCE A NON-ORBIFOLD GERM AT ALL?
======================================================================

THE FORK (a frontier action, not closure).  My main line says L1 fails via Vakil's
Murphy's-law surfaces, i.e. in NEGATIVE Kaehler-Einstein.  If a homogeneous E > 0
example could instead produce a non-orbifold germ, that would be far more striking
AND would contradict the survey's conjecture ("Homogeneous Einstein metrics with
E > 0 are rigid", survey line 2184).  Two live worlds:

  WORLD A  the eps(g) = g class can produce a non-orbifold germ.
           => a positive-curvature route to L1-false exists; the survey's
              rigidity conjecture is false; my dim-4 route is not the only one.
  WORLD B  it cannot.  => negative KE is the UNIQUE route, my main line is forced,
              and the homogeneous / symmetric regime is closed for good.

DISCRIMINATOR.  The germ is Z(kappa), kappa = kappa_{d0} + higher, d0 the first
order at which an equivariant is allowed (EXP-012).  The germ's TANGENT CONE is
contained in the zero cone of kappa_{d0}.  So compute that cone and its dimension.

  dim 0  ->  germ = {0}, a point: trivially an orbifold.
  dim 1  ->  germ has local dimension <= 1 everywhere, hence IS locally
             equidimensional, so the local-dimension certificate CANNOT fire.
             It could still fail to be an orbifold if the germ has >= 3 arcs
             through 0 (an orbifold germ R^m/Gamma has CONNECTED link for m >= 2,
             and at most 2 points for m = 1), so the number of W-ORBITS of
             critical rays is what must be counted, not merely the dimension.
  dim >= 2  ->  WORLD A is live.

PREDICTION MATRIX (written before running):
  A: for some REALISED g, the leading cone is >= 2-dimensional, or splits into
     >= 3 distinct W-orbits of rays.
  B: for every realised g, the cone is {0} or a SINGLE W-orbit of rays.

WHICH g ARE REALISED?  Per the survey, only:
    su(m)          cases (1),(3),(5) of Thm 9.8(i), plus SU(3)/T^2 and N_{1,1}
    su(n)+su(n)    case (2)
    e6             case (4)
No other simple algebra occurs.  An exotic possibility in, say, so(8) is therefore
irrelevant unless a space realising it is found; that is the one way WORLD A returns.

METHOD.  By Chevalley restriction (Broer; BHMW arXiv:2102.07168 §3 -- this reduction
is PUBLISHED, not mine) the question moves to the Cartan h = R^r with Weyl group W.
At the leading order the equivariant space is spanned by gradients of invariants
(verified degree by degree in EXP-012), so kappa_{d0} = grad Phi with Phi a
W-invariant polynomial on h.  Solve grad Phi = 0 on the unit sphere of h and count
W-orbits.

*** BUG CAUGHT BY THE POSITIVE CONTROL, 2026-07-20 -- READ THIS ***
The first version solved for the TANGENTIAL part of grad Phi to vanish, i.e. for
critical points of Phi RESTRICTED TO THE SPHERE.  That is a different equation.  For
Phi homogeneous of degree d, Euler gives <grad Phi, x> = d*Phi(x), so

        grad Phi(x) = 0   <=>   (tangential part = 0)  AND  Phi(x) = 0,

and the radial condition Phi(x) = 0 is exactly what the first version dropped.  It
duly reported nonzero critical rays for su(3) and su(5) -- ODD m, where the survey
(Thm 9.11(ii)) proves Q = 0.  The control fired, the run was discarded, and the
solver now imposes the FULL gradient.  A version that had only ever been run on even
m would have looked perfect.

CONTROLS:
  C1  su(m), Phi = p3: the critical set must reproduce survey Thm 9.11(i) EXACTLY --
      x_i = +-t in equal numbers, nonempty iff m is EVEN.  Published; this is the
      positive control for the whole method, and it is what caught the bug above.
  C2  degrees all even, Phi = a*p2^2 + b*p4 on R^r.  Closed form, by hand:
      d_j Phi = 4 x_j (a||x||^2 + b x_j^2), so each coordinate is 0 or satisfies
      x_j^2 = -(a/b)||x||^2.  With k nonzero coordinates, summing gives
      ||x||^2 = k*(-a/b)*||x||^2, hence  k = -b/a,  which must be a POSITIVE INTEGER
      <= r (and a/b < 0 for x_j^2 > 0).  Nonzero critical points therefore exist only
      on a codimension-1 set of coefficients, and then form ONE W-orbit.

      *** SECOND ERROR CAUGHT, 2026-07-20: I first wrote k = -a/b.  The numerics
      disagreed on four rows and the NUMERICS WERE RIGHT.  This is door 2 exactly --
      the machine check existed, my hand algebra did not survive it, and had I only
      run rows where a = -b (where -a/b and -b/a coincide at 1) I would have seen
      perfect agreement and shipped the wrong formula. ***
  C3  e6 at d0 = 3: Phi = p2^2, grad ~ ||X||^2 X, zero set exactly {0}.
"""
import math
import sys

import numpy as np
from scipy.optimize import least_squares

rng = np.random.default_rng(20260720)


# ---------- W-invariant polynomials and their gradients on the Cartan ----------

def phi_p3_su(x):
    return np.sum(x ** 3)


def grad_p3_su(x):
    """gradient of sum x^3 on the hyperplane sum x = 0 (projected)."""
    g = 3 * x ** 2
    return g - g.mean()


def phi_quartic_even(x, a, b):
    return a * np.sum(x ** 2) ** 2 + b * np.sum(x ** 4)


def grad_quartic_even(x, a, b):
    return 4 * a * np.sum(x ** 2) * x + 4 * b * x ** 3


def phi_D4(x, a, b, c):
    return a * np.sum(x ** 2) ** 2 + b * np.sum(x ** 4) + c * np.prod(x)


def grad_D4(x, a, b, c):
    gp = np.array([np.prod([x[j] for j in range(4) if j != i]) for i in range(4)])
    return 4 * a * np.sum(x ** 2) * x + 4 * b * x ** 3 + c * gp


# ---------- solve grad Phi = 0 on the unit sphere ----------

# Exact ray counts, from the closed forms printed below -- NOT from the solver.
#
# WHY.  `solve_cone` is random multistart least-squares, so "no solution found" is not
# "no solution exists", and every verdict in this file is of that shape.  At the
# n_starts=400 this file originally used, it returned 69 rays for su(8) where the closed
# form gives C(8,4) = 70, 79 where 2^3*C(5,3) = 80, and 30-31 where 2^5 = 32 -- and printed
# `ok` on all three, because the ok flag only ever looked at the number of ORBITS.  A
# false-null machine certifying that a cone is empty is the one instrument this programme
# has already been burned by.  So: the exact count is now an input, it is asserted, and
# n_starts is set to a value at which the assertions actually pass (measured: 1500 suffices
# for all three; 2500 is used for margin).
N_STARTS = 2500
N_STARTS_QUICK = 900


def rays_su(m):
    """grad p3 on traceless su(m): critical set = {x_i = +-t in equal numbers}."""
    return math.comb(m, m // 2) if m % 2 == 0 else 0


def rays_quartic(r, a, b):
    """x_j(a||x||^2 + b x_j^2) = 0: k = -b/a nonzero coords, each +-, k of r chosen."""
    ratio = -b / a
    k = round(ratio)
    if abs(ratio - k) > 1e-9 or not (1 <= k <= r):
        return 0
    return 2 ** k * math.comb(r, k)


def solve_cone(grad, dim, traceless=False, n_starts=3000, tol=1e-9):
    """Zeros of the FULL gradient, normalised to the unit sphere.
    Residuals: grad(x) = 0, ||x||^2 = 1, and (optionally) sum x = 0."""
    def resid(x):
        r = list(grad(x)) + [x @ x - 1.0]
        if traceless:
            r.append(x.sum())
        return np.array(r)

    sols = []
    for _ in range(n_starts):
        x0 = rng.normal(size=dim)
        if traceless:
            x0 -= x0.mean()
        n = np.linalg.norm(x0)
        if n < 1e-8:
            continue
        x0 /= n
        out = least_squares(resid, x0, xtol=1e-15, ftol=1e-15, gtol=1e-15)
        if np.max(np.abs(resid(out.x))) < tol:
            sols.append(out.x)
    uniq = []
    for s in sols:
        if not any(np.linalg.norm(s - u) < 1e-5 for u in uniq):
            uniq.append(s)
    return uniq


def orbit_key_signed(x, nd=4):
    """W-orbit invariant for signed permutations (B/C/D): sorted |x_i|."""
    return tuple(np.round(np.sort(np.abs(x)), nd))


def orbit_key_D4(x, nd=4):
    """W-orbit invariant for D_r: sorted |x_i| AND the sign of the product.

    WHY THIS EXISTS.  `orbit_key_signed` above is the invariant of W(B_r) -- all sign
    changes.  The D_4 probe's potential contains c * prod(x_i), the Pfaffian, which is
    invariant only under EVEN sign changes: it is W(D_4)-invariant, and W(D_4) has index 2
    in W(B_4).  Keying the probe by sorted |x_i| therefore MERGES two W(D_4) orbits into
    one, and the probe was built precisely to detect several orbits.  Using the B-key made
    the escape hatch report that it had not fired.  Measured with both keys below.
    """
    return (tuple(np.round(np.sort(np.abs(x)), nd)), int(np.sign(np.prod(x))))


def orbit_key_perm(x, nd=4):
    """W-orbit invariant for S_m (su case): sorted x_i, canonicalised up to sign."""
    a = tuple(np.round(np.sort(x), nd))
    b = tuple(np.round(np.sort(-x), nd))
    return min(a, b)


if __name__ == "__main__":
    QUICK = "--quick" in sys.argv
    ns = N_STARTS_QUICK if QUICK else N_STARTS
    failures = []

    print("=" * 88)
    print("EXP-014 -- the leading zero cone in the eps(g) = g class"
          + ("   [--quick: reduced sweep, same assertions]" if QUICK else ""))
    print("=" * 88)
    print(f"  solver: random multistart least-squares, n_starts={ns}, dedup 1e-5.")
    print("  Every ray count below is ASSERTED against a closed form.  A multistart")
    print("  solver cannot prove a cone empty, so nothing here rests on 'not found'")
    print("  alone: the empty rows are the ones where the closed form says k is not an")
    print("  admissible integer, and the nonempty rows must hit the exact count.")

    print("\n  C1  g = su(m), leading obstruction grad p3 (kappa_2).")
    print("      Survey Thm 9.11 (published): critical set = {x_i = +-t in EQUAL")
    print("      numbers}, nonempty iff m EVEN.  rays = C(m, m/2).")
    print(f"      {'m':>3s} {'rays':>6s} {'exact':>6s} {'W-orbits':>9s} {'expected':>10s}"
          f" {'':>5s}  representative")
    for m in ((3, 4, 6) if QUICK else (3, 4, 5, 6, 8)):
        sols = solve_cone(grad_p3_su, m, traceless=True, n_starts=ns)
        orbits = {orbit_key_perm(s) for s in sols}
        want = rays_su(m)
        ok = (len(sols) == want) and (len(orbits) == (1 if want else 0))
        if not ok:
            failures.append(f"C1 su({m}): {len(sols)} rays / {len(orbits)} orbits, "
                            f"exact {want} rays / {1 if want else 0} orbit")
        rep = np.round(np.sort(sols[0]), 3) if sols else None
        print(f"      {m:3d} {len(sols):6d} {want:6d} {len(orbits):9d} "
              f"{'1 orbit' if want else 'EMPTY':>10s} "
              f"{'ok' if ok else 'FAIL':>5s}  {rep if rep is not None else '{0}'}")

    print("\n  C2  degrees all even, Phi = a*p2^2 + b*p4 on R^r, r = 5.")
    print("      Closed form: x_j(a||x||^2 + b x_j^2) = 0, so k nonzero coords need")
    print("      k = -b/a a positive integer <= r.  Otherwise the cone is {0}.")
    print("      rays = 2^k * C(r,k).")
    r = 5
    print(f"      {'a':>7s} {'b':>7s} {'-b/a':>8s} {'rays':>6s} {'exact':>6s}"
          f" {'orbits':>7s} {'k found':>10s} {'predicted':>10s} {'':>5s}")
    cases = ([(1.0, -1.0), (1.0, -2.0), (1.0, -6.0), (1.0, 1.0)] if QUICK else
             [(1.0, -1.0), (1.0, -2.0), (1.0, -3.0), (1.0, -5.0), (1.0, -6.0),
              (2.0, -1.0), (1.0, -0.4), (1.0, 1.0), (0.7, -0.3137), (1.0, -1.7)])
    for a, b in cases:
        sols = solve_cone(lambda x: grad_quartic_even(x, a, b), r, n_starts=ns)
        orbits = {orbit_key_signed(s) for s in sols}
        ks = sorted({int(np.sum(np.abs(s) > 1e-4)) for s in sols})
        ratio = -b / a
        pred = int(round(ratio)) if (abs(ratio - round(ratio)) < 1e-9
                                     and 1 <= round(ratio) <= r) else None
        want = rays_quartic(r, a, b)
        ok = (len(sols) == want) and ((ks == [pred]) if pred else (len(sols) == 0))
        if not ok:
            failures.append(f"C2 a={a} b={b}: {len(sols)} rays, exact {want}, k={ks}")
        print(f"      {a:7.3f} {b:7.3f} {ratio:8.4f} {len(sols):6d} {want:6d}"
              f" {len(orbits):7d} {str(ks):>10s}"
              f" {str(pred) if pred else 'cone={0}':>10s} {'ok' if ok else 'FAIL':>5s}")

    print("\n  C3  g = e6, leading obstruction (kappa_3) = grad(p2^2) ~ ||X||^2 X.")
    print("      ||X||^2 X = 0 <=> X = 0 on a compact real form: cone = {0}, a POINT.")
    print("      An identity, no numerics needed.  ||X||^2 > 0 for X != 0.")

    print("\n  D_4 PROBE -- NOT a realised case, and IT FIRES.  so(8) has TWO degree-4")
    print("  basic invariants (sum x^4 and the Pfaffian), so this asks whether RICHER")
    print("  Weyl data could give several orbits, i.e. whether the class is tame by")
    print("  accident or by structure.  Counted with BOTH keys, because the Pfaffian is")
    print("  W(D_4)-invariant and NOT W(B_4)-invariant: sorted|x| alone merges two")
    print("  W(D_4) orbits into one and reports that the hatch did not fire.")
    print(f"      {'a':>6s} {'b':>6s} {'c':>6s} {'rays':>6s} {'W(B4) key':>10s}"
          f" {'W(D4) key':>10s}")
    d4_rows = ([(1.0, -1.0, 0.8), (1.0, -1.0, 0.0)] if QUICK else
               [(1.0, -1.0, 0.8), (1.0, -2.0, 1.5), (0.5, -1.3, 2.0),
                (1.0, -3.0, 0.5), (1.0, -1.0, 0.0)])
    d4_orbits = []
    for (a, b, c) in d4_rows:
        sols = solve_cone(lambda x: grad_D4(x, a, b, c), 4, n_starts=ns)
        nb = len({orbit_key_signed(s) for s in sols})
        nd = len({orbit_key_D4(s) for s in sols})
        d4_orbits.append(nd)
        print(f"      {a:6.2f} {b:6.2f} {c:6.2f} {len(sols):6d} {nb:10d} {nd:10d}")
    nonempty = [n for n in d4_orbits if n > 0]
    if nonempty and max(nonempty) < 2:
        failures.append("D_4 probe: every nonempty row gave a single W(D_4) orbit; the "
                        "measured value was 2 when this assertion was written, so either "
                        "the solver regressed or the key is wrong again")

    print("\n" + "=" * 88)
    print("""  READ THE VERDICT OFF THE TABLE, NOT OFF THIS TEXT.

  The realised algebras are ONLY su(m), su(n)+su(n), e6.  For su(m) and e6 the
  computed cone is {0} or a SINGLE W-orbit of rays.  su(n)+su(n) is NOT of this
  form -- there Q = V x V and the leading coefficient is a PAIR -- and it is NOT
  computed in this file.

  WHAT THE QUOTIENT LOOKS LIKE, which is the actual certificate:
      0 orbits  -> a point
      1 orbit   -> a ray      (a half-line; R/+- , an orbifold)
      2 orbits  -> a line     (R, a manifold)
      >=3       -> a wedge of >=3 half-lines, which is NOT locally R^m/Gamma
  So the orbifold conclusion needs <= 2 orbits, not exactly 1.  The realised cases
  give 1.  The D_4 probe gives 2.

  THE D_4 PROBE FIRES.  Two W(D_4) orbits, in every nonempty row.  So the tameness
  of the realised class is ONE ORBIT away from failing, and it is a fact about WHICH
  ALGEBRAS OCCUR, not a consequence of equivariance in general.  The earlier reading
  of this file -- 'it also returned a single orbit' -- came from counting with the
  W(B_4) key, which cannot see the Pfaffian's sign.""")

    print("\n" + "=" * 88)
    if failures:
        print(f"  EXP-014 FAILED ({len(failures)}):")
        for f in failures:
            print(f"    - {f}")
        sys.exit(1)
    print("  EXP-014: every ray count matches its closed form; the D_4 probe fires.")
