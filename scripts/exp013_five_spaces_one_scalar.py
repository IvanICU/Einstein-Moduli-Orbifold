"""
EXP-013 — the third-order question for the spaces of survey Thm 9.8(i).
*** TITLE CORRECTED 2026-07-20: it is FOUR scalars and ONE PAIR, not five scalars. ***
================================================================================

CORRECTION (see exp020_survey_error_case2.py and RETRACTION_su_n.md).  This file
originally said "five spaces, five scalars", taking Q for case (2) from survey
Thm 9.11(i), which states it is "isomorphic to its diagonal image in su(m)+su(m)".
THAT STATEMENT IS IN ERROR: the diagonal is not invariant under G = SU(m) x SU(m)
acting factorwise, so it cannot be the zero set of the equivariant map kappa_2.  The
cubic invariants of su(m)+su(m) are exactly p3(X) and p3(Y), so Q = V x V -- a TWO
parameter family, in agreement with BHMW Lemma 3.3.  Hence case (2) carries a PAIR

    kappa_3(X,Y) = ( a||X||^2 X + b||Y||^2 X ,  a||Y||^2 Y + b||X||^2 Y )

and the count is four scalars plus (a,b).  Cases (1),(3),(4),(5) have g SIMPLE and are
unaffected -- the collapse argument below stands for them.

WHAT THE SURVEY SAYS (2507.18463, verbatim, lines 1979-1996 and 2022-2024):

  "In each of the cases (1)-(5) it turns out that eps(g) = g as a G-module -- that
   is, the space of IED is abstractly isomorphic to the space of Killing fields."

  "For (1), (3) and (5), the second order obstruction Psi is a nonzero multiple of
   the unique invariant cubic form on g = su(m), resp. in case (2) of a particular
   invariant cubic form on g = su(n) + su(n).  On the exceptional space (4), the
   second order obstruction vanishes identically as there are no invariant cubic
   forms on e6."

  Thm 9.11(i): Q = {X in su(m) : X^2 = (tr X^2 / m) Id}  in cases (1),(3),(5);
               its diagonal image in case (2);  ALL of e6 in case (4).

  "The S-stability of E6/F4 (4) as well as THE INTEGRABILITY TO THIRD ORDER ON ALL
   OF THE SPACES (1)-(5) IS CURRENTLY UNCLEAR, but we strongly suspect the
   symmetric Einstein metrics to be rigid."

THE CLAIM PROVED HERE.  On Q -- the second-order-integrable locus -- the third
order obstruction is FORCED by equivariance to have the single form

        kappa_3(X)  =  c * ||X||^2 * X ,        c a real scalar,

in the cases where g is SIMPLE -- (1),(3),(4),(5).  Since ||X||^2 > 0 for every
X != 0 on a compact real form,

        c != 0  <=>  Q_3 = {0}  <=>  the metric is rigid, germ = a point.

So for those the open question is not a variety to analyse but a single real number,
zero or not.  Case (2) is NOT of this form -- see the correction at the top.

TWO INDEPENDENT ARGUMENTS, BOTH RUN BELOW.

  (A) KOSTANT / degree counting.  kappa_3 lives in Hom_G(Sym^3 g, g), which by
      Kostant is spanned by { p^a * grad p_i : sum a_j d_j + d_i - 1 = 3 }.
        case (4), g = e6, degrees 2,5,6,8,9,12  -> ONE generator, p2 * grad p2.
        cases (1),(3),(5), g = su(m), degrees 2..m -> TWO generators,
             grad p4  and  p2 * grad p2   (only ONE if m = 3, where p4 does not exist).
      Two generators is more than one -- so for su(m) the form is NOT forced on all
      of g.  It is forced ON Q, which is argument (B).

  (B) RESTRICTION TO Q.  On Q one has X^2 = lambda*Id with lambda = tr(X^2)/m.
      Hence X^3 = lambda*X and the two su(m) generators COLLAPSE:
             grad p4    ~  traceless(X^3) = lambda * X       (already traceless)
             p2*grad p2 ~  tr(X^2) * X    = m*lambda * X
      Both are proportional to ||X||^2 * X.  The 2-dimensional space of allowed
      cubic equivariants restricts to a 1-DIMENSIONAL space of maps on Q.
      For e6 nothing to collapse: the space was already 1-dimensional on all of g.

CONTROLS (each must pass before the conclusion is read):
  K1  Q is nonempty and nonzero exactly when m is EVEN  (survey Thm 9.11(ii))
  K2  on Q, traceless(X^3) is exactly proportional to X, with ratio tr(X^2)/m
  K3  the proportionality constant is NEGATIVE (X skew-Hermitian => X^2 <= 0)
  K4  OFF Q the two generators are genuinely independent -- so the collapse is a
      property of Q, not a degeneracy of the code
  K5  the degree count reproduces the survey's own second-order statement:
      dim Hom_G(Sym^2 su(m), su(m)) = 1  (the unique invariant cubic) and
      dim Hom_G(Sym^2 e6, e6) = 0  (no invariant cubic on e6)
"""
import numpy as np


def traceless(M):
    return M - np.trace(M) / M.shape[0] * np.eye(M.shape[0])


def rnd_su(m, rng):
    A = rng.normal(size=(m, m)) + 1j * rng.normal(size=(m, m))
    X = A - A.conj().T
    return traceless(X)


def on_Q(m, rng):
    """random element of Q = {X in su(m) : X^2 proportional to Id}.
    Eigenvalues must be +-i*a in equal numbers -> needs m even."""
    if m % 2:
        return None
    a = abs(rng.normal()) + 0.3
    D = np.diag([1j * a] * (m // 2) + [-1j * a] * (m // 2))
    A = rng.normal(size=(m, m)) + 1j * rng.normal(size=(m, m))
    U, _ = np.linalg.qr(A)
    return U @ D @ U.conj().T


if __name__ == "__main__":
    rng = np.random.default_rng(20260720)
    print("=" * 84)
    print("EXP-013 -- four scalars and one pair (title corrected; see docstring)")
    print("=" * 84)

    print("\n  K1/K2/K3: on Q, does traceless(X^3) collapse onto X ?")
    print(f"  {'m':>3s} {'|Q|':>8s} {'ratio X^3->X':>18s} {'tr(X^2)/m':>14s} "
          f"{'agree':>7s} {'sign':>6s}")
    for m in (3, 4, 5, 6, 8):
        X = on_Q(m, rng)
        if X is None:
            print(f"  {m:3d} {'EMPTY':>8s}   m odd: eigenvalues +-ia cannot balance a"
                  f" traceless X  ->  Q = 0, RIGID already at 2nd order")
            continue
        X3 = traceless(X @ X @ X)
        r = np.trace(X3.conj().T @ X).real / np.trace(X.conj().T @ X).real
        lam = np.trace(X @ X).real / m
        prop = np.allclose(X3, r * X, atol=1e-10)
        print(f"  {m:3d} {'nonzero':>8s} {r:18.10f} {lam:14.10f} "
              f"{'YES' if prop and abs(r - lam) < 1e-9 else 'NO':>7s} "
              f"{'neg' if r < 0 else 'POS':>6s}")

    print("\n  K4: OFF Q the two generators grad p4 ~ traceless(X^3) and")
    print("      p2*grad p2 ~ tr(X^2)*X must be INDEPENDENT (else the collapse is a bug)")
    for m in (4, 6):
        worst = 0.0
        for _ in range(50):
            X = rnd_su(m, rng)
            u = traceless(X @ X @ X)
            v = np.trace(X @ X).real * X
            cos = abs(np.trace(u.conj().T @ v).real) / (
                np.linalg.norm(u) * np.linalg.norm(v))
            worst = max(worst, cos)
        print(f"      su({m}): max |cos angle| over 50 generic X = {worst:.6f}"
              f"   {'INDEPENDENT (ok)' if worst < 0.999 else 'FAIL -- collapsed everywhere'}")

    print("\n  K5: second-order degree count must reproduce the survey's own statement")
    import exp012_kostant_obstruction_order as K
    for name, degs in [("su(3)", [2, 3]), ("su(4)", [2, 3, 4]),
                       ("su(6)", [2, 3, 4, 5, 6]), ("e6", [2, 5, 6, 8, 9, 12])]:
        d2 = K.equivariant_dim(degs, 2)
        d3 = K.equivariant_dim(degs, 3)
        want = "unique invariant cubic" if name != "e6" else "NO invariant cubic"
        ok = (d2 == 1) if name != "e6" else (d2 == 0)
        print(f"      {name:6s} dim Hom(Sym^2 g,g) = {d2}   dim Hom(Sym^3 g,g) = {d3}"
              f"   survey says: {want:22s} {'ok' if ok else 'FAIL'}")

    print("\n" + "=" * 84)
    print("""  CONCLUSION

    On Q, in the cases with g SIMPLE -- (1),(3),(4),(5) -- the space of allowed cubic
    equivariants is ONE-dimensional and spanned by ||X||^2 * X.  (Case (2) is NOT:
    there Q = V x V and kappa_3 carries a PAIR (a,b); see exp020.)  Therefore

        kappa_3|_Q (X) = c * ||X||^2 * X,     c in R,

    and because ||X||^2 > 0 for X != 0 on a compact real form,

        c != 0  =>  Q_3 = {0}  =>  RIGID, germ = a point, trivially an orbifold
        c = 0   =>  the first obstruction moves to 4th order, where for e6 the
                    allowed space is spanned by grad p5 -- whose zero locus in e6
                    is a genuinely nontrivial cone, so the germ could be singular.

    The survey's "integrability to third order on all of the spaces (1)-(5) is
    currently unclear" is therefore exactly the question: are these five numbers
    nonzero?  Not five varieties.  Five scalars.

    STATUS OF THE FIVE SCALARS
      case (1) SU(m)/SO(m), m even        c_1 : NOT COMPUTED
      case (2) SU(n)                      c_2 : NOT COMPUTED
      case (3) SU(2n)/Sp(n)               c_3 : NOT COMPUTED
      case (4) E6/F4                      c_4 : NOT COMPUTED  (here Q = ALL of e6,
                                                so c_4 alone decides the whole germ)
      case (5) Gr_2(C^n)                  c_5 : NOT COMPUTED
    STATUS OF EXP-001'S NUMBER: RETRACTED.  It reported kappa_3/||h||^2 = -3.895e-02
    for an SU(4) case.  Its H_2 misses the complement equation by 19% and, more
    importantly, it uses the path coefficient c = 1 where the correct value is 1/2 --
    about 97% of its error is that factor of two.  Corrected value -1/48, confirmed to
    12 digits by a Cauchy integral and by a Newton solve sharing no code path.
    But see RETRACTION_su_n.md: -1/48 is NOT an invariant (the invariant is
    a/lambda = -2/9), the whole computation lives in the LEFT-INVARIANT sector which
    is Derdzinski-Gal 2014, and it measures only 'a' on ONE EDGE of Q = V x V.  It
    settles nothing on its own.
""")
