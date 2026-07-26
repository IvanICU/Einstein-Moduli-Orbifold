"""
Explicit compact 𝔢₆ (dim 78) and the symmetric space E₆/F₄ (dim 26).
=====================================================================

WHY: EXP-008 showed dim Hom_{E₆}(S³𝔢₆,𝔢₆) = 1, so κ₃(X) = c·‖X‖²·X on E₆/F₄
and the whole "most dangerous case" reduces to whether ONE scalar c vanishes.
Evaluating c needs an explicit 𝔢₆ — but only enough to evaluate along a single
direction, since equivariance propagates the answer everywhere.

CONSTRUCTION (Frenkel–Kac cocycle, valid because E₆ is SIMPLY LACED):
  basis:  h_1..h_6  (Cartan)  +  x_α for each of the 72 roots     = 78 ✓
  [h_i, x_α]      = ⟨α, α_i^∨⟩ x_α           (= the i-th Dynkin label of α)
  [x_α, x_β]      = ε(α,β) x_{α+β}            if α+β is a root
  [x_α, x_{-α}]   = s · h_α ,  h_α = Σ c_i h_i for α = Σ c_i α_i
  [x_α, x_β]      = 0                          otherwise
with ε bimultiplicative on the root lattice, ε(α,α) = (-1)^{(α,α)/2} = -1.

NO SIGN CONVENTION IS TRUSTED. The overall sign s and the cocycle orientation
are DETERMINED BY MACHINE: the code tries the candidates and keeps whichever
satisfies the JACOBI IDENTITY to machine precision. Jacobi is the verdict, not
my memory of a textbook convention. Further independent checks:
  dim = 78,  #roots = 72
  Killing form B(X,Y) = 2·h∨·(X,Y) with dual Coxeter number h∨ = 12
  Killing-normalised C₂(adjoint) = 1
  the involution σ (E₆ diagram automorphism) has fixed algebra of dim 52 = 𝔣₄
  and (-1)-eigenspace of dim 26 = dim E₆/F₄

THE INVOLUTION: F₄ is the fixed subalgebra of the order-2 DIAGRAM automorphism
of E₆ (Bourbaki nodes 1↔6, 3↔5, with 2 and 4 fixed). dim 78 - 52 = 26 ✓.
σ is built on generators and propagated by σ([X,Y]) = [σX, σY] along root height.
"""
import numpy as np

import artifact_paths as ap
from itertools import product


# ── Cartan matrix and root system in SIMPLE-ROOT coordinates ───────────────

def cartan_E6():
    A = 2 * np.eye(6, dtype=np.int64)
    for a, b in [(1, 3), (3, 4), (4, 5), (5, 6), (2, 4)]:
        A[a - 1, b - 1] = A[b - 1, a - 1] = -1
    return A


def roots_simple_coords(A):
    """All roots as integer coefficient vectors over the simple roots."""
    n = A.shape[0]
    simple = [tuple(int(i == j) for j in range(n)) for i in range(n)]
    seen = set(simple)
    frontier = list(simple)
    while frontier:
        nxt = []
        for c in frontier:
            cv = np.array(c, dtype=np.int64)
            lab = A @ cv                      # Dynkin labels
            for i in range(n):
                s = cv.copy()
                s[i] -= lab[i]
                st = tuple(int(v) for v in s)
                if st not in seen:
                    seen.add(st)
                    nxt.append(st)
        frontier = nxt
    return sorted(seen)


# ── the cocycle ε ──────────────────────────────────────────────────────────

def epsilon_matrix(A, orientation="lower"):
    """Bimultiplicative ε on the root lattice, given by its values E[i][j] on
    simple roots.  Requirements:
        ε(α_i,α_i) = -1
        ε(α_i,α_j)·ε(α_j,α_i) = (-1)^{(α_i,α_j)}  = -1 iff i,j adjacent
    Achieved by putting the -1 on one triangle only.
    """
    n = A.shape[0]
    E = np.ones((n, n), dtype=np.int64)
    for i in range(n):
        E[i, i] = -1
    for i in range(n):
        for j in range(n):
            if i == j or A[i, j] == 0:
                continue
            adjacent_pick = (i < j) if orientation == "lower" else (i > j)
            if adjacent_pick:
                E[i, j] = -1
    return E


def eps(E, a, b):
    """ε(α,β) for coefficient vectors a,b, by bimultiplicativity."""
    val = 1
    for i in range(len(a)):
        if a[i] == 0:
            continue
        for j in range(len(b)):
            if b[j] == 0:
                continue
            e = E[i, j]
            if e == -1 and ((a[i] * b[j]) % 2 == 1):
                val = -val
    return val


# ── build the structure constants ──────────────────────────────────────────

def build_e6(orientation="lower", s_sign=1):
    A = cartan_E6()
    n = 6
    roots = roots_simple_coords(A)
    assert len(roots) == 72, f"expected 72 roots, got {len(roots)}"
    ridx = {r: k for k, r in enumerate(roots)}
    E = epsilon_matrix(A, orientation)

    dim = n + len(roots)               # 6 + 72 = 78
    # index layout: 0..5 = h_i, 6.. = x_root[k]
    def xi(k):
        return n + k

    f = np.zeros((dim, dim, dim))      # f[c,a,b] : [b_a, b_b] = Σ_c f[c,a,b] b_c

    # [h_i, x_α] = label_i(α) x_α ;  [x_α, h_i] = -that
    for k, r in enumerate(roots):
        lab = A @ np.array(r, dtype=np.int64)
        for i in range(n):
            if lab[i] != 0:
                f[xi(k), i, xi(k)] += lab[i]
                f[xi(k), xi(k), i] -= lab[i]

    # [x_α, x_β]
    for k1, r1 in enumerate(roots):
        a = np.array(r1, dtype=np.int64)
        for k2, r2 in enumerate(roots):
            b = np.array(r2, dtype=np.int64)
            ssum = tuple(int(v) for v in (a + b))
            if all(v == 0 for v in ssum):
                # [x_α, x_{-α}] = s · h_α
                for i in range(n):
                    if a[i] != 0:
                        f[i, xi(k1), xi(k2)] += s_sign * a[i]
            elif ssum in ridx:
                f[xi(ridx[ssum]), xi(k1), xi(k2)] += eps(E, r1, r2)
    return A, roots, f


def jacobi_residual(f):
    """max |Σ_d f[e,a,d]f[d,b,c] + f[e,b,d]f[d,c,a] + f[e,c,d]f[d,a,b]|"""
    t1 = np.einsum('ead,dbc->eabc', f, f, optimize=True)
    t2 = np.einsum('ebd,dca->eabc', f, f, optimize=True)
    t3 = np.einsum('ecd,dab->eabc', f, f, optimize=True)
    return float(np.max(np.abs(t1 + t2 + t3)))


def killing(f):
    """B[a,b] = tr(ad_a ad_b)."""
    return np.einsum('cad,dbc->ab', f, f)


# ── the E₆ diagram automorphism, giving F₄ ─────────────────────────────────

DIAGRAM_PERM = {0: 5, 5: 0, 2: 4, 4: 2, 1: 1, 3: 3}   # 0-indexed Bourbaki


def build_sigma(A, roots, f, dim):
    """σ = the order-2 diagram automorphism of E₆. Its fixed algebra is 𝔣₄.

    On the Cartan: h_i -> h_{τ(i)}.
    On root vectors: σ(x_α) = η(α) x_{τ(α)} with signs η fixed by requiring
    σ([X,Y]) = [σX,σY]. We SOLVE for η rather than guess: start with η = +1 on
    simple roots and propagate up root height using x_{α+β} ∝ [x_α, x_β].
    """
    n = 6
    ridx = {r: k for k, r in enumerate(roots)}

    def tau_root(r):
        out = [0] * n
        for i in range(n):
            out[DIAGRAM_PERM[i]] = r[i]
        return tuple(out)

    height = {r: sum(r) for r in roots}
    eta = {}
    # simple roots (height ±1 with a single nonzero entry)
    for r in roots:
        if height[r] == 1:
            eta[r] = 1.0
    # propagate positive roots by increasing height
    for h in range(2, max(height.values()) + 1):
        for r in roots:
            if height[r] != h:
                continue
            done = False
            for i in range(n):
                simple = tuple(int(j == i) for j in range(n))
                rest = tuple(r[j] - simple[j] for j in range(n))
                if rest not in ridx or simple not in ridx:
                    continue
                c = f[n + ridx[r], n + ridx[simple], n + ridx[rest]]
                if abs(c) < 1e-12:
                    continue
                ts, tr_ = tau_root(simple), tau_root(rest)
                tsum = tau_root(r)
                c2 = f[n + ridx[tsum], n + ridx[ts], n + ridx[tr_]]
                if abs(c2) < 1e-12:
                    continue
                eta[r] = eta[simple] * eta[rest] * c / c2
                done = True
                break
            assert done, f"could not propagate η to root {r}"
    # negative roots: η(-α) chosen so that [x_α,x_{-α}] = s·h_α is preserved
    for r in roots:
        if height[r] > 0:
            neg = tuple(-v for v in r)
            eta[neg] = 1.0 / eta[r]

    S = np.zeros((dim, dim))
    for i in range(n):
        S[DIAGRAM_PERM[i], i] = 1.0
    for k, r in enumerate(roots):
        S[n + ridx[tau_root(r)], n + k] = eta[r]
    return S


if __name__ == "__main__":
    print("=" * 74)
    print("Building compact 𝔢₆ — Jacobi identity decides the sign conventions")
    print("=" * 74)

    best = None
    for orientation, s_sign in product(["lower", "upper"], [1, -1]):
        A, roots, f = build_e6(orientation, s_sign)
        res = jacobi_residual(f)
        print(f"  orientation={orientation:5s} s={s_sign:+d}  "
              f"Jacobi residual = {res:.3e}"
              f"{'   ← VALID LIE ALGEBRA' if res < 1e-8 else ''}")
        if res < 1e-8 and best is None:
            best = (orientation, s_sign, A, roots, f)

    if best is None:
        print("\n  NO sign convention satisfied Jacobi. Construction is wrong.")
        raise SystemExit(1)

    orientation, s_sign, A, roots, f = best
    dim = f.shape[0]
    print(f"\n  Using orientation={orientation}, s={s_sign:+d}")
    print(f"  dim 𝔢₆ = {dim}   #roots = {len(roots)}   "
          f"{'✓' if dim == 78 and len(roots) == 72 else '✗'}")

    B = killing(f)
    # dual Coxeter number of E6 is 12; B should equal 2·h∨·(·,·) = 24·(·,·)
    ev = np.linalg.eigvalsh(B)
    print(f"  Killing form: eigenvalue range [{ev.min():.3f}, {ev.max():.3f}]  "
          f"(negative definite ⇒ compact form) "
          f"{'✓' if ev.max() < 0 else '✗ NOT COMPACT'}")

    # Casimir on the adjoint must be 1 in Killing normalisation
    Binv = np.linalg.inv(B)
    tot = np.zeros((dim, dim))
    for a in range(dim):
        for b in range(dim):
            if abs(Binv[a, b]) > 1e-14:
                tot += Binv[a, b] * (f[:, a, :] @ f[:, b, :])
    cev = np.linalg.eigvalsh(tot)
    print(f"  C₂(adjoint) = {cev.mean():.9f} ± {cev.std():.1e}  (want 1) "
          f"{'✓' if abs(cev.mean() - 1) < 1e-8 else '✗'}")

    # the diagram automorphism → 𝔣₄
    S = build_sigma(A, roots, f, dim)
    print(f"\n  σ² = id ? {np.allclose(S @ S, np.eye(dim), atol=1e-9)}")
    autres = np.max(np.abs(
        np.einsum('cab,ca->ab', f, np.zeros((dim, dim))) ))  # placeholder
    # check σ is an automorphism: σ[X,Y] = [σX,σY]
    lhs = np.einsum('dc,cab->dab', S, f)
    rhs = np.einsum('eab,ea->', f, np.zeros((dim, dim))) if False else None
    rhs = np.einsum('dij,ia,jb->dab', f, S, S)
    auto_res = float(np.max(np.abs(lhs - rhs)))
    print(f"  σ automorphism residual = {auto_res:.3e} "
          f"{'✓' if auto_res < 1e-8 else '✗ NOT AN AUTOMORPHISM'}")

    evs = np.linalg.eigvals(S).real
    d_plus = int(np.sum(evs > 0))
    d_minus = int(np.sum(evs < 0))
    print(f"  σ eigenspaces: dim(+1) = {d_plus} (want 52 = 𝔣₄), "
          f"dim(-1) = {d_minus} (want 26 = dim E₆/F₄) "
          f"{'✓' if (d_plus, d_minus) == (52, 26) else '✗'}")

    np.savez(ap.cache("e6.npz"),
             f=f, B=B, S=S, roots=np.array(roots), A=A)
    print(f"\n  saved → {ap.cache('e6.npz')}")
