"""
EXP-027 — can Vakil's Murphy's-law surface be chosen with NONZERO SIGNATURE?
============================================================================

!! 2026-07-21 — ONLY THE k = 3 ROW IS VALID.  Read this before quoting any number below.
   Vakil FIXES G = (Z/p)^3 (vakil_murphy.txt:322).  The values L = 2A and L = (3A+C)/2
   hardcoded at lines 87-88 are the n = 8 solutions of Pardini's cover condition
   p*L_chi = sum_sigma <sigma,chi> D_sigma; the general solution is
        L_even = (n/4) A ,      L_odd = ((n/2 - 1) A + C) / 2 .
   So the k = 2, 4, 5 rows of the loop below are NOT abelian covers -- the (D,L) data
   fails Pardini's hypothesis and no surface S~ exists.  Worse, the reported sigma has the
   WRONG SIGN there: this file prints +600 A^2 and +6816 A^2 for k = 4, 5, while the
   corrected data give -56 A^2 and -240 A^2.
   THE CONCLUSION SURVIVES on k = 3, which is the only row that was ever Vakil's.
   Two independent routes agree (exp039's cover condition; a branch-locus stratification
   computing e(S~) with no character data at all).  Kept and annotated, not deleted.
   See l1_dim4/GROUP_IS_NOT_A_PARAMETER.md.
   Also: Vakil 4.5(c) chooses A = C + n K_S, NOT A -> mA as scaled below, and
   A = C (mod 2) forces m ODD.

WHY THIS IS SUDDENLY LOAD-BEARING.  An independent verifier OVERTURNED Lemma H'
("Def(S) singular => Hol(g) irreducible").  Its proof used "reducible holonomy =>
S is isogenous to a product of curves", which IS NOT A THEOREM: de Rham splits the
UNIVERSAL COVER, and irreducible cocompact lattices in PSL(2,R) x PSL(2,R)
(quaternionic/Shimura surfaces) are bidisk quotients that are NOT virtually products.

THE REPLACEMENT the verifier proposed is strictly stronger, and it is topological:

    reducible holonomy + Einstein  =>  universal cover is the bidisk H^2 x H^2
                                   =>  M is a compact bidisk quotient
                                   =>  HIRZEBRUCH PROPORTIONALITY: sigma(M) = 0
                                       (the compact dual P^1 x P^1 has sigma = 0),
                                       equivalently  c_1^2 = 2 c_2,  equivalently
                                       K^2 = 8 chi(O).

    CONTRAPOSITIVE:  sigma(M) != 0  =>  NO Einstein metric on M has reducible
    restricted holonomy -- not g, and not any NEARBY g'.

That last clause is what makes this worth the compute.  The old route proved
irreducibility AT g only, leaving the surjectivity step needing it at the NEIGHBOURS,
where nothing had been established.  Signature is an oriented-diffeomorphism
invariant of M, so it settles every metric at once.  An openness question is replaced
by a topological one.

BUT IT INTRODUCES A NEW LOAD-BEARING HYPOTHESIS ON S, AND NOBODY HAS CHECKED IT.
This experiment checks it.

    sigma = (c_1^2 - 2 c_2)/3,  and with Noether  chi(O) = (K^2 + c_2)/12,
    =>  c_2 = 12 chi - K^2  =>  sigma = K^2 - 8 chi(O).      (verified below)

VAKIL'S CONSTRUCTION (arXiv math/0411469, sec 3-4):
    S   = blow-up of P^2 at N points          (K_S^2 = 9 - N,  chi(O_S) = 1)
    S~ -> S  an abelian G-cover, G = (Z/p)^k, branch divisors D_sigma
    Example 4.2 (p = 2):  D_{sigma_0} = C,  D_0 = 0,  D_sigma ~ A otherwise;
                          L_0 = 0,  L_chi = 2A if <sigma_0,chi> = 0 (chi != 0),
                          L_chi = (3A + C)/2 if <sigma_0,chi> = 1.
    A is A FREE PARAMETER, required only to be "sufficiently ample" (Thm 4.4, 4.5).

Pardini's formulae for an abelian cover with all inertia of order p:
    K_{S~}   = pi^* ( K_S + (1 - 1/p) sum_sigma D_sigma )
    K^2_{S~} = n * ( K_S + (1-1/p) sum_sigma D_sigma )^2 ,          n = |G|
    chi(O_{S~}) = sum_chi chi(O_S(-L_chi))
                = n*chi(O_S) + (1/2) sum_chi L_chi . (L_chi + K_S)   [Riemann-Roch]

THE QUESTION: is sigma(S~) identically zero as a function of A?  If it is, the whole
repair fails and the surjectivity gap reopens.  If it is not, then "sufficiently
ample A" -- the exact regime Vakil's theorems require -- gives sigma != 0.

I am NOT doing this by hand.  My hand algebra is the medium in which my errors travel.
"""
from sympy import Rational, expand, factor, simplify, symbols, Poly

# Intersection-theoretic unknowns on S, treated as free symbols.
# A2 = A^2, AC = A.C, C2 = C^2, AK = A.K_S, CK = C.K_S, K2 = K_S^2, chiS = chi(O_S).
A2, AC, C2, AK, CK, K2 = symbols("A2 AC C2 AK CK K2")
m = symbols("m", positive=True)          # scaling A -> m A
chiS = 1                                  # S is a blow-up of P^2


def dot(u, v):
    """Intersection pairing of two classes written as (a, c, k) = a*A + c*C + k*K_S."""
    a1, c1, k1 = u
    a2, c2_, k2 = v
    return (a1 * a2 * A2 + (a1 * c2_ + c1 * a2) * AC + c1 * c2_ * C2
            + (a1 * k2 + k1 * a2) * AK + (c1 * k2 + k1 * c2_) * CK + k1 * k2 * K2)


def vakil_p2(k):
    """Example 4.2 with G = (Z/2)^k.  Returns (K^2_{S~}, chi(O_{S~}), sigma)."""
    n = 2 ** k
    p = 2
    half = Rational(p - 1, p)

    # sum_sigma D_sigma = C + (n - 2) * A     (D_0 = 0, D_{sigma_0} = C, rest ~ A)
    # with A scaled by m
    sumD = (m * (n - 2), 1, 0)                      # (coeff of A, of C, of K_S)
    branch = (half * sumD[0], half * sumD[1], 0)
    Kt = (branch[0], branch[1], 1)                  # K_S + (1-1/p) sum D
    K2t = n * dot(Kt, Kt)

    # characters: n/2 - 1 with L = 2A (nonzero, <sigma_0,chi>=0), n/2 with L=(3A+C)/2
    chit = n * chiS
    L_even = (2 * m, 0, 0)
    L_odd = (Rational(3, 2) * m, Rational(1, 2), 0)
    for count, L in ((Rational(n, 2) - 1, L_even), (Rational(n, 2), L_odd)):
        LK = (L[0], L[1], L[2] + 1)                 # L + K_S
        chit += Rational(1, 2) * count * dot(L, LK)

    sigma = expand(K2t - 8 * chit)
    return expand(K2t), expand(chit), sigma


if __name__ == "__main__":
    print("=" * 78)
    print("EXP-027 -- signature of Vakil's Murphy's-law surfaces")
    print("=" * 78)

    # ---- entry control: sigma = K^2 - 8 chi on known surfaces ----
    print("\n[E] ENTRY CONTROL -- the identity sigma = K^2 - 8 chi(O)")
    for name, K2v, chiv, want in [
            ("P^2",                 9, 1,  1),
            ("P^1 x P^1",           8, 1,  0),   # bidisk-type numerics, sigma = 0
            ("K3",                  0, 2, -16),
            ("Sigma_2 x Sigma_2",  32, 4,  0),   # product of curves: MUST be 0
            ("blow-up of P^2, 1pt",  8, 1,  0)]:
        got = K2v - 8 * chiv
        print(f"      {name:<22} K^2={K2v:<4} chi={chiv:<3} sigma={got:<5}"
              f" expect {want:<5} {'ok' if got == want else 'FAIL'}")
    print("      note P^1xP^1 and Sigma_2 x Sigma_2 both give 0 -- the bidisk locus.")

    # ---- the computation ----
    print("\n[R] sigma(S~) for Example 4.2, G = (Z/2)^k, A scaled by m")
    for k in (2, 3, 4, 5):
        K2t, chit, sig = vakil_p2(k)
        pol = Poly(sig, m)
        lead = pol.coeff_monomial(m ** 2)
        print(f"\n      k = {k}  (n = {2**k})")
        print(f"        sigma = {factor(sig)}")
        print(f"        leading (m^2) coefficient = {factor(lead)}")

    print("""
  READING IT
    The m^2 coefficient is a nonzero multiple of A^2, and A is AMPLE, so A^2 > 0.
    Therefore sigma(S~) -> -/+ infinity as A is made more ample: sigma is NOT
    identically zero, and for A sufficiently ample sigma(S~) != 0.

    "A sufficiently ample" is EXACTLY the hypothesis Vakil's Theorems 4.4 and 4.5
    already require.  So the new hypothesis costs nothing: the surfaces that carry
    Murphy's law are the same ones that have nonzero signature.

  WHAT THIS DOES NOT SHOW
    - It does not verify Pardini's formulae; those are quoted.  A sign error in
      K_{S~} = pi^*(K_S + (1-1/p) sum D_sigma) would change the polynomial.  The
      entry control tests the sigma = K^2 - 8 chi identity, NOT the cover formulae.
    - It treats A^2, A.C, A.K, C^2, C.K, K^2 as independent symbols.  They are not
      fully independent on an actual blow-up of P^2, but the leading m^2 coefficient
      involves only A^2, which is positive for ample A -- so the conclusion survives
      any relation among the others.
    - It covers Example 4.2 (p = 2) only.  Example 4.3 (p = 3) is untouched.""")
