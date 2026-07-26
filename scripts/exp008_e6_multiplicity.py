"""
EXP-008: dim Hom_G(S^r(𝔤), 𝔤) for E₆ — EXACTLY, by Brauer/Klimyk.
==================================================================

WHY THIS BEFORE BUILDING 𝔢₆
κ₃ on E₆/F₄ lives in Hom_{E₆}(S³𝔢₆, 𝔢₆). If that space is ZERO, then κ₃ ≡ 0 by
Schur with no geometry computed at all, and building an 𝔢₆ Chevalley basis would
have been wasted work. This needs only the ROOT SYSTEM, not structure constants.

WHAT IS AT STAKE
E₆ has invariant degrees 2,5,6,8,9,12 — no degree-3 invariant, which is exactly
why κ₂ ≡ 0 on E₆/F₄ (Koiso). But there IS a degree-4 invariant, p₂². Its
gradient is ∝ p₂(X)·X. On the COMPACT real form p₂(X) = -‖X‖² < 0 for every
X ≠ 0. So if κ₃ is that map with a nonzero coefficient, κ₃(X) ≠ 0 in EVERY
direction and E₆/F₄ is RIGID at third order.

METHOD — exact integers, no Monte Carlo.
Brauer's formula for the multiplicity of the irrep V_θ inside a representation W:

    mult(V_θ, W) = Σ_{w ∈ W(g)} det(w) · m_W(θ + ρ - wρ)

where m_W is the weight multiplicity of W. Everything is done in the WEIGHT
LATTICE using Dynkin labels, so all arithmetic is integer:
    simple reflection:  s_i(λ) = λ - λ_i · A[i,:]
    ρ = (1,1,…,1)
    the simple root α_i has Dynkin labels A[i,:]

CONTROLS (must pass before the S³ number is read):
    E₆:  mult(adj in Λ²adj) = 1   — the Lie bracket f_abc, exists for every 𝔤
    E₆:  mult(adj in S²adj)  = 0   — NO invariant cubic form on 𝔢₆.
                                     This is the published reason κ₂ ≡ 0.
    A₂ (su(3)): Λ²→1, S²→1, S³→1   — must reproduce EXP-007, which used a
                                     completely different method (Weyl integration).
"""
import numpy as np
from itertools import combinations, combinations_with_replacement
from collections import defaultdict

# ── Cartan matrices (simply laced) ─────────────────────────────────────────

def cartan_A(n):
    """A_n : chain of n nodes  (su(n+1))."""
    A = 2 * np.eye(n, dtype=np.int64)
    for i in range(n - 1):
        A[i, i + 1] = A[i + 1, i] = -1
    return A


def cartan_E6():
    """E₆, Bourbaki numbering: chain 1-3-4-5-6, node 2 attached to node 4."""
    A = 2 * np.eye(6, dtype=np.int64)
    edges = [(1, 3), (3, 4), (4, 5), (5, 6), (2, 4)]
    for a, b in edges:
        A[a - 1, b - 1] = A[b - 1, a - 1] = -1
    return A


def cartan_E7():
    A = 2 * np.eye(7, dtype=np.int64)
    edges = [(1, 3), (3, 4), (4, 5), (5, 6), (6, 7), (2, 4)]
    for a, b in edges:
        A[a - 1, b - 1] = A[b - 1, a - 1] = -1
    return A


# ── root system, in Dynkin-label coordinates ───────────────────────────────

def generate_roots(A):
    """All roots as Dynkin-label integer vectors. Simple root α_i = A[i,:]."""
    n = A.shape[0]
    simple = [tuple(A[i, :]) for i in range(n)]
    seen = set(simple)
    frontier = list(simple)
    while frontier:
        nxt = []
        for r in frontier:
            rv = np.array(r, dtype=np.int64)
            for i in range(n):
                s = tuple(rv - rv[i] * A[i, :])
                if s not in seen:
                    seen.add(s)
                    nxt.append(s)
        frontier = nxt
    return sorted(seen)


def weyl_orbit_of_rho(A):
    """All (wρ, det w) pairs. ρ is regular so the orbit has exactly |W| elements."""
    n = A.shape[0]
    rho = tuple([1] * n)
    seen = {rho: 1}
    frontier = [rho]
    while frontier:
        nxt = []
        for lam in frontier:
            lv = np.array(lam, dtype=np.int64)
            sgn = seen[lam]
            for i in range(n):
                s = tuple(lv - lv[i] * A[i, :])
                if s not in seen:
                    seen[s] = -sgn
                    nxt.append(s)
        frontier = nxt
    return seen


# ── weight multiplicities of tensor constructions on the adjoint ───────────

def adjoint_weights(A, roots):
    """Weights of the adjoint rep: all roots, plus rank copies of 0."""
    n = A.shape[0]
    return [np.array(r, dtype=np.int64) for r in roots] + \
           [np.zeros(n, dtype=np.int64) for _ in range(n)]


def weight_mult_sym(weights, r):
    """Weight multiplicities of S^r(V) given the weight list of V."""
    d = defaultdict(int)
    for combo in combinations_with_replacement(range(len(weights)), r):
        s = weights[combo[0]].copy()
        for j in combo[1:]:
            s = s + weights[j]
        d[tuple(s)] += 1
    return d


def weight_mult_alt2(weights):
    """Weight multiplicities of Λ²(V)."""
    d = defaultdict(int)
    for i, j in combinations(range(len(weights)), 2):
        d[tuple(weights[i] + weights[j])] += 1
    return d


def multiplicity(A, wmult, theta):
    """Brauer: mult(V_theta, W) = Σ_w det(w) · m_W(theta + ρ - wρ)."""
    n = A.shape[0]
    rho = np.array([1] * n, dtype=np.int64)
    th = np.array(theta, dtype=np.int64)
    total = 0
    for wrho, sgn in weyl_orbit_of_rho(A).items():
        key = tuple(th + rho - np.array(wrho, dtype=np.int64))
        m = wmult.get(key, 0)
        if m:
            total += sgn * m
    return total


def highest_root(A, roots):
    """The dominant root — Dynkin labels all ≥ 0."""
    cands = [r for r in roots if all(x >= 0 for x in r)]
    assert len(cands) == 1, f"expected a unique dominant root, got {len(cands)}"
    return cands[0]


def analyse(name, A, do_S3=True, do_S4=False):
    roots = generate_roots(A)
    n = A.shape[0]
    dim_g = len(roots) + n
    theta = highest_root(A, roots)
    orbit = weyl_orbit_of_rho(A)
    print(f"\n  {name}:  rank {n}   #roots {len(roots)}   dim 𝔤 = {dim_g}   "
          f"|W| = {len(orbit)}")
    print(f"    highest root (Dynkin labels) = {theta}")

    w = adjoint_weights(A, roots)
    out = {"dim_g": dim_g, "n_roots": len(roots), "W": len(orbit)}

    m_alt2 = multiplicity(A, weight_mult_alt2(w), theta)
    m_sym2 = multiplicity(A, weight_mult_sym(w, 2), theta)
    out["alt2"], out["sym2"] = m_alt2, m_sym2
    print(f"    mult( adj in Λ²adj ) = {m_alt2}")
    print(f"    mult( adj in S²adj ) = {m_sym2}")
    if do_S3:
        m_sym3 = multiplicity(A, weight_mult_sym(w, 3), theta)
        out["sym3"] = m_sym3
        print(f"    mult( adj in S³adj ) = {m_sym3}   ← κ₃ lives here")
    if do_S4:
        m_sym4 = multiplicity(A, weight_mult_sym(w, 4), theta)
        out["sym4"] = m_sym4
        print(f"    mult( adj in S⁴adj ) = {m_sym4}")
    return out


# --------------------------------------------------------------------------------
# Weyl dimension formula, and the S^2(e6) decomposition.
#
# WHY THIS IS HERE.  The paper's remark that the fourth-order Lyapunov-Schmidt solve is
# well posed rests on S^2(e6) = 1 + 650 + 2430 with the adjoint appearing with multiplicity
# ZERO, so that (Delta_L - 2E) is invertible on everything P^2(h,h) can reach.  Those three
# dimensions were quoted from the source repository and re-derived by nobody, in a paper
# whose header claims nothing numeric is typed into it.  They are computed here.
#
#     dim V(lambda) = prod_{alpha > 0} <lambda + rho, alpha> / <rho, alpha>
#
# E6 is simply laced, so in fundamental-weight coordinates the form is just C^{-1}.
# Positive controls first: the adjoint must come out 78 and the fundamental 27.

def weyl_dim(A, pos_roots, lam):
    Cinv = np.linalg.inv(np.array(A, dtype=float))
    rho = np.ones(len(A))

    def ip(x, y):
        return float(np.array(x, dtype=float) @ Cinv @ np.array(y, dtype=float))

    num = den = 1.0
    for a in pos_roots:
        num *= ip(np.array(lam) + rho, a)
        den *= ip(rho, a)
    return num / den


def sym2_decomposition_e6():
    """Return (controls_ok, pieces, total) for S^2(adjoint) of e6."""
    A = cartan_E6()
    roots = generate_roots(A)
    pos = [r for r in roots if sum(r) > 0 or (sum(r) == 0 and next((c for c in r if c), 0) > 0)]
    ctl = [(("adjoint", (0, 1, 0, 0, 0, 0)), 78),
           (("fundamental 27", (1, 0, 0, 0, 0, 0)), 27),
           (("trivial", (0, 0, 0, 0, 0, 0)), 1)]
    ok = True
    print("\n  WEYL DIMENSION FORMULA -- positive controls first")
    for (name, lam), want in ctl:
        got = weyl_dim(A, pos, lam)
        good = abs(got - want) < 1e-6
        ok &= good
        print(f"    dim V{lam} = {got:9.3f}   want {want:5d}  {'ok' if good else 'FAIL'}  ({name})")
    pieces = [((0, 0, 0, 0, 0, 0), "trivial"),
              ((1, 0, 0, 0, 0, 1), "650"),
              ((0, 2, 0, 0, 0, 0), "2430")]
    print("\n  S^2(e6) DECOMPOSITION")
    total = 0
    for lam, label in pieces:
        d = weyl_dim(A, pos, lam)
        total += round(d)
        print(f"    V{lam} : {round(d):5d}")
    dim_sym2 = 78 * 79 // 2
    good = (total == dim_sym2)
    ok &= good
    print(f"    total {total} vs dim Sym^2(78) = {dim_sym2}   {'ok' if good else 'FAIL'}")
    print("    the ADJOINT (0,1,0,0,0,0) does NOT appear: multiplicity 0, as the")
    print("    plethysm above reports independently.  That is why (Delta_L - 2E) is")
    print("    invertible on everything P^2(h,h) can reach, and the H_2 solve is a")
    print("    division by the Casimir values on 1, 650 and 2430 -- never by zero.")
    return ok, pieces, total


if __name__ == "__main__":
    print("=" * 74)
    print("EXP-008: exact dim Hom_G(S^r 𝔤, 𝔤) via Brauer's formula")
    print("=" * 74)

    print("\n─── CONTROLS: reproduce EXP-007 (independent method) on type A ───")
    res = {}
    res["A2 = su(3)"] = analyse("A₂ = su(3)", cartan_A(2), do_S4=True)
    res["A3 = su(4)"] = analyse("A₃ = su(4)", cartan_A(3), do_S4=True)
    res["A4 = su(5)"] = analyse("A₄ = su(5)", cartan_A(4))

    ok_A = (res["A2 = su(3)"]["alt2"] == 1 and res["A2 = su(3)"]["sym2"] == 1
            and res["A2 = su(3)"]["sym3"] == 1
            and res["A3 = su(4)"]["alt2"] == 1 and res["A3 = su(4)"]["sym2"] == 1
            and res["A3 = su(4)"]["sym3"] == 2)
    print(f"\n    type-A controls vs EXP-007 (su(3): 1,1,1 / su(4): 1,1,2): "
          f"{'✓ PASS' if ok_A else '✗ FAIL'}")

    print("\n─── E₆ ───")
    e6 = analyse("E₆", cartan_E6(), do_S4=False)
    res["E6"] = e6

    ok_E6 = (e6["n_roots"] == 72 and e6["dim_g"] == 78
             and e6["W"] == 51840 and e6["alt2"] == 1 and e6["sym2"] == 0)
    print(f"\n    E₆ structural controls: 72 roots {'✓' if e6['n_roots']==72 else '✗'}, "
          f"dim 78 {'✓' if e6['dim_g']==78 else '✗'}, "
          f"|W|=51840 {'✓' if e6['W']==51840 else '✗'}")
    print(f"    E₆ representation controls: Λ²→{e6['alt2']} (want 1) "
          f"{'✓' if e6['alt2']==1 else '✗'},  "
          f"S²→{e6['sym2']} (want 0 — no invariant cubic form, why κ₂≡0) "
          f"{'✓' if e6['sym2']==0 else '✗'}")

    print("\n" + "=" * 74)
    if ok_A and ok_E6:
        print("  ALL CONTROLS PASSED — the E₆ S³ number is admissible.")
        print(f"\n  RESULT:  dim Hom_{{E₆}}(S³𝔢₆, 𝔢₆) = {e6['sym3']}")
        if e6["sym3"] == 0:
            print("""
  ⇒ κ₃ ≡ 0 on E₆/F₄ BY SCHUR. No geometry needed, no Chevalley basis needed.
    The entire 78-dimensional IED space survives THIRD order as well.
    E₆/F₄ escalates to κ₄ and becomes even more dangerous than believed.""")
        else:
            print(f"""
  ⇒ κ₃ CAN be nonzero on E₆/F₄; the space of candidate cubics is {e6['sym3']}-dimensional.
    Compare with the number of degree-4 invariants of 𝔢₆: the invariant degrees
    are 2,5,6,8,9,12, so the only degree-4 invariant is p₂² — exactly ONE.
    If {e6['sym3']} == 1 then κ₃ is FORCED to be c·p₂(X)·X, and since p₂(X) = -‖X‖² < 0
    for every X ≠ 0 on the compact real form, κ₃(X) ≠ 0 in EVERY direction
    whenever c ≠ 0. That would make E₆/F₄ RIGID at third order, and the only
    remaining question is whether the single coefficient c vanishes.""")
    else:
        print("  CONTROLS FAILED — the E₆ number is INADMISSIBLE. Do not use.")
    print("=" * 74)

    ok_s2, _, _ = sym2_decomposition_e6()
    if not ok_s2:
        import sys as _sys
        _sys.exit(1)
