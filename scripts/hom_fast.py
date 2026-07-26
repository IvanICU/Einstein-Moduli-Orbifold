"""
Matrix-free dim Hom_H(V, W) via the H-Casimir.
==============================================

The dense implementation in ied_casimir.hom_H_dimension forms a Gram matrix of
size (ds·dt)² and multiplies dh of them. For E₆/F₄ that is
    Hom(𝔭, S²₀𝔭):  26·350  =  9100   →  9100²  ≈ 8.3e7 entries, 52 matmuls at
                                        9100³ ≈ 7.5e11 flops each  → ~13 min
    Hom(𝔥, S²₀𝔭):  52·350  = 18200   →  18200² ≈ 3.3e8, and 18200³·52 ≈ 3e14
                                        → HOURS.
Same trap that forced SU(8)/Sp(4) to be dropped earlier.

FIX. Hom_H(V,W) = ker of the H-action on Hom(V,W), and since each generator acts
SKEW-symmetrically (w.r.t. the Frobenius inner product, because ad is skew on
both V and W under an invariant metric), the Casimir
        Cas(M) = -Σ_A L_A(L_A(M)) ,   L_A(M) = ρ_W(X_A)·M - M·ρ_V(X_A)
is positive semidefinite with  ker Cas = Hom_H(V,W).
Applying Cas costs only dh·(dt²ds + dt·ds²) ≈ 3.5e8 flops — under a second —
and never forms a (ds·dt)² matrix. The smallest eigenvalues come from a
matrix-free Lanczos (scipy eigsh on a LinearOperator).

The nullity is read off a SPECTRAL GAP, not an absolute threshold: Cas has
integer-like eigenvalues bounded away from 0, so the zero cluster is separated
by orders of magnitude. The gap is reported so it can be audited rather than
trusted.
"""
import numpy as np
from scipy.sparse.linalg import LinearOperator, eigsh


def hom_dim_fast(rho_V, rho_W, k=8, verbose=False):
    """dim Hom_H(V,W) as the nullity of the H-Casimir, matrix free.

    rho_V, rho_W: lists of generator matrices (the ad-action of an 𝔥 basis).
    Returns (nullity, eigenvalues, gap_ratio).
    """
    ds = rho_V[0].shape[0]
    dt = rho_W[0].shape[0]
    N = ds * dt
    RV = np.ascontiguousarray(np.stack(rho_V))
    RW = np.ascontiguousarray(np.stack(rho_W))

    def apply(vec):
        M = vec.reshape(dt, ds)
        out = np.zeros_like(M)
        for A in range(RV.shape[0]):
            L = RW[A] @ M - M @ RV[A]
            out += RW[A] @ L - L @ RV[A]
        return (-out).ravel()

    op = LinearOperator((N, N), matvec=apply, dtype=float)
    kk = min(k, N - 2)
    ev = eigsh(op, k=kk, which="SA", return_eigenvectors=False, tol=0)
    ev = np.sort(ev)

    # nullity from the spectral gap: everything below 1e-6 * (first big one)
    pos = ev[ev > 1e-9 * max(abs(ev[-1]), 1.0)]
    scale = pos[0] if len(pos) else 1.0
    nullity = int(np.sum(ev < 1e-6 * scale))
    gap = (scale / max(abs(ev[nullity - 1]), 1e-300)) if nullity > 0 else np.inf
    if verbose:
        print(f"      Casimir low spectrum: {np.array2string(ev[:kk], precision=3)}")
        print(f"      nullity = {nullity}, gap ratio = {gap:.2e}")
    return nullity, ev, gap


def selfcheck():
    """Positive controls on su(n) symmetric spaces where the dense code already
    gave literature-matching answers (12/12). Both routes must agree."""
    import symspace as ss
    import ied_casimir as ic
    print("  self-check of the matrix-free Hom against the dense implementation:")
    for label, n, typ, k in [("SU(3)/SO(3)", 3, "AI", None),
                             ("SU(4)/Sp(2)=S5", 4, "AII", None),
                             ("CP^2", 3, "AIII", 1),
                             ("Gr_2(C^4)", 4, "AIII", 2)]:
        basis = ss.su_n_basis(n)
        f, B = ss.structure_constants(basis, killing_coeff=2 * n)
        sig = (ss.involution_AI(n) if typ == "AI" else
               ss.involution_AII(n // 2) if typ == "AII" else
               ss.involution_AIII(n, k))
        Hc, Pc = ss.split_hp(basis, sig, B)
        adP, adH, adS20, _ = ic.build_H_action(f, Hc, Pc, B)
        dh = Hc.shape[1]
        rp = [adP[A] for A in range(dh)]
        rh = [adH[A] for A in range(dh)]
        rs = [adS20[A] for A in range(dh)]
        dense_p, _ = ic.hom_H_dimension(rp, rs)
        dense_h, _ = ic.hom_H_dimension(rh, rs)
        fast_p, _, gp = hom_dim_fast(rp, rs)
        fast_h, _, gh = hom_dim_fast(rh, rs)
        ok = (dense_p == fast_p) and (dense_h == fast_h)
        print(f"    {label:16s} dense=({dense_p},{dense_h})  fast=({fast_p},{fast_h})  "
              f"gaps=({gp:.1e},{gh:.1e})  {'✓' if ok else '✗ MISMATCH'}")


if __name__ == "__main__":
    selfcheck()
