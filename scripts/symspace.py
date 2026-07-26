"""
General compact irreducible symmetric space engine.
====================================================
Given a compact simple Lie algebra 𝔤 with an involution σ, builds:
  𝔤 = 𝔥 ⊕ 𝔭,  M = G/H with the normal metric g = -B|_𝔭
and computes:
  - Einstein constant λ (verifies Ric = λ g)
  - curvature operator R̊ on S²₀(𝔭), its H-isotypic eigenvalues r_α
  - the IED condition C_G(μ) = 2 r_α

Reference: Besse "Einstein Manifolds" Ch. 7; Koiso 1980.
For a symmetric space, Δ_L on TT tensors acts on the G-rep V_μ ⊗ Hom-piece as
  Δ_L = C_G(μ) - 2 R̊ ,
so IED (Δ_L h = 2λ h with λ absorbed into the normalization) becomes
  C_G(μ) = 2 r_α  on the H-irrep W_α ⊂ S²₀(𝔭).
"""
import numpy as np


# ══════════════════════════════════════════════════════════════════
#  Lie algebra construction: su(n) with an explicit basis
# ══════════════════════════════════════════════════════════════════

def su_n_basis(n):
    """Orthogonal basis of su(n) (skew-Hermitian traceless n×n).
    Returns array of shape (n²-1, n, n), complex.
    """
    basis = []
    # Off-diagonal symmetric:  (E_jk + E_kj) * i / sqrt(2)
    for j in range(n):
        for k in range(j + 1, n):
            M = np.zeros((n, n), dtype=complex)
            M[j, k] = 1j / np.sqrt(2)
            M[k, j] = 1j / np.sqrt(2)
            basis.append(M)
    # Off-diagonal antisymmetric:  (E_jk - E_kj) / sqrt(2)
    for j in range(n):
        for k in range(j + 1, n):
            M = np.zeros((n, n), dtype=complex)
            M[j, k] = 1.0 / np.sqrt(2)
            M[k, j] = -1.0 / np.sqrt(2)
            basis.append(M)
    # Diagonal (Cartan): i * diag(...) traceless
    for j in range(1, n):
        d = np.zeros(n, dtype=complex)
        d[:j] = 1.0
        d[j] = -float(j)
        d = d / np.sqrt(j * (j + 1))
        basis.append(1j * np.diag(d))
    B = np.array(basis)
    assert B.shape[0] == n * n - 1, f"su({n}) basis size {B.shape[0]} != {n*n-1}"
    return B


def structure_constants(basis, killing_coeff):
    """Structure constants f[c,a,b] with [T_a,T_b] = Σ_c f[c,a,b] T_c,
    and the Killing form B[a,b] = killing_coeff * Re tr(T_a T_b).
    For su(n): Killing form B(X,Y) = 2n tr(XY), so killing_coeff = 2n.
    """
    m = len(basis)
    Bmat = np.zeros((m, m))
    for a in range(m):
        for b in range(m):
            Bmat[a, b] = killing_coeff * np.real(np.trace(basis[a] @ basis[b]))
    Binv = np.linalg.inv(Bmat)

    f = np.zeros((m, m, m))
    for a in range(m):
        for b in range(m):
            comm = basis[a] @ basis[b] - basis[b] @ basis[a]
            bvec = np.array([killing_coeff * np.real(np.trace(comm @ basis[d]))
                             for d in range(m)])
            f[:, a, b] = Binv @ bvec
    return f, Bmat


# ══════════════════════════════════════════════════════════════════
#  Involutions
# ══════════════════════════════════════════════════════════════════

def involution_AI(n):
    """SU(n)/SO(n), type AI:  σ(X) = conj(X).
    𝔥 = so(n) (real skew-symmetric), dim 𝔭 = (n-1)(n+2)/2.
    """
    return lambda X: np.conj(X)


def involution_AIII(n, k):
    """SU(n)/S(U(k)×U(n-k)), type AIII: σ(X) = D X D, D = diag(-1^k, 1^{n-k}).
    G/H = Gr_k(C^n); for k=1 this is CP^{n-1}.

    THESE ARE THE HERMITIAN SYMMETRIC SPACES — 𝔥 has a centre, so 𝔭 is of
    COMPLEX type and End_H(𝔭) is 2-dimensional. This is exactly the class that
    exposes the missing TT correction: without it the instrument reports
    dim K_g = dim 𝔤 on every CP^n (truth 0) and twice the truth on Grassmannians.
    Dropping type AIII from a control set makes a broken instrument look sound.
    """
    D = np.diag([-1.0] * k + [1.0] * (n - k)).astype(complex)
    return lambda X: D @ X @ D


def involution_AII(n):
    """SU(2n)/Sp(n), type AII:  σ(X) = J conj(X) J^{-1},
    J = [[0, I_n], [-I_n, 0]].
    𝔥 = sp(n), dim 𝔭 = (2n-1)(n+1) - 1  ... computed at runtime.
    """
    N = 2 * n
    J = np.zeros((N, N), dtype=complex)
    J[:n, n:] = np.eye(n)
    J[n:, :n] = -np.eye(n)
    Jinv = np.linalg.inv(J)
    return lambda X: J @ np.conj(X) @ Jinv


# ══════════════════════════════════════════════════════════════════
#  Split into 𝔥 ⊕ 𝔭
# ══════════════════════════════════════════════════════════════════

def split_hp(basis, sigma, Bmat):
    """Split the Lie algebra into ±1 eigenspaces of σ.
    Returns (H_coords, P_coords): each is a matrix whose COLUMNS are
    coordinate vectors (in the given basis) spanning 𝔥 resp. 𝔭.
    """
    m = len(basis)
    Binv = np.linalg.inv(Bmat)

    # Matrix of σ in the given basis
    S = np.zeros((m, m))
    for a in range(m):
        img = sigma(basis[a])
        # coordinates of img: solve B(img, T_d) = Σ_c coef_c B(T_c, T_d)
        killing_coeff = Bmat[0, 0] / np.real(np.trace(basis[0] @ basis[0]))
        bvec = np.array([killing_coeff * np.real(np.trace(img @ basis[d]))
                         for d in range(m)])
        S[:, a] = Binv @ bvec

    # σ² = id check
    assert np.allclose(S @ S, np.eye(m), atol=1e-9), "σ is not an involution"

    evals, evecs = np.linalg.eig(S)
    evals = np.real(evals)
    H_cols = np.real(evecs[:, evals > 0.5])
    P_cols = np.real(evecs[:, evals < -0.5])

    # orthonormalize each block w.r.t. -B (positive definite on compact 𝔤)
    def bortho(cols):
        G = cols.T @ (-Bmat) @ cols
        L = np.linalg.cholesky(G)
        return cols @ np.linalg.inv(L).T

    return bortho(H_cols), bortho(P_cols)


# ══════════════════════════════════════════════════════════════════
#  Curvature on 𝔭 and the operator R̊ on S²₀(𝔭)
# ══════════════════════════════════════════════════════════════════

def symmetric_space_data(f, Bmat, Hc, Pc, name=""):
    """Compute all geometric data for the symmetric space.

    Hc, Pc: columns are (-B)-orthonormal coordinate vectors for 𝔥, 𝔭.
    In this basis the normal metric g = -B|_𝔭 is the identity.
    """
    m = f.shape[0]
    dh, dp = Hc.shape[1], Pc.shape[1]
    out = {"name": name, "dim_h": dh, "dim_p": dp}

    # bracket in the (Hc,Pc) frame:  [p_i, p_j] = Σ_α  Cpp[α,i,j] h_α
    #                                [h_α, p_j] = Σ_k  Chp[k,α,j] p_k
    # f[c,a,b] contracted with the frames
    #   [p_i,p_j]^c = Σ_{ab} Pc[a,i] Pc[b,j] f[c,a,b]
    PP = np.einsum('cab,ai,bj->cij', f, Pc, Pc)          # (m, dp, dp)
    HP = np.einsum('cab,aA,bj->cAj', f, Hc, Pc)          # (m, dh, dp)

    # project onto 𝔥 resp. 𝔭  (frames are (-B)-orthonormal ⇒ dual = (-B)·col)
    Hdual = (-Bmat) @ Hc     # (m, dh)
    Pdual = (-Bmat) @ Pc     # (m, dp)

    Cpp = np.einsum('cij,cA->Aij', PP, Hdual)            # 𝔥-component of [𝔭,𝔭]
    Cpp_p = np.einsum('cij,ck->kij', PP, Pdual)          # 𝔭-component (must vanish)
    Chp = np.einsum('cAj,ck->kAj', HP, Pdual)            # 𝔭-component of [𝔥,𝔭]
    Chp_h = np.einsum('cAj,cB->BAj', HP, Hdual)          # 𝔥-component (must vanish)

    out["symmetric_check_pp"] = float(np.max(np.abs(Cpp_p)))
    out["symmetric_check_hp"] = float(np.max(np.abs(Chp_h)))

    # Riemann tensor of the normal metric on a symmetric space:
    #   R(X,Y)Z = -[[X,Y],Z]          (compact type, g = -B)
    #   R_{ijkl} = g(R(p_i,p_j)p_k, p_l) = -⟨[[p_i,p_j],p_k], p_l⟩
    #            = -Σ_α Cpp[α,i,j] · Chp[l,α,k]
    R4 = -np.einsum('Aij,lAk->ijkl', Cpp, Chp)

    # Ricci (frame is g-orthonormal): Ric(Y,Z) = Σ_i g(R(e_i,Y)Z, e_i) = Σ_i R_{iYZi}
    Ric = np.einsum('ijki->jk', R4)
    lam_diag = np.diag(Ric)
    out["lambda"] = float(np.mean(lam_diag))
    out["einstein_dev"] = float(np.max(np.abs(Ric - out["lambda"] * np.eye(dp))))

    # ─── R̊ on S²(𝔭):  R̊(h)_{ik} = Σ_{jl} R_{ijkl} h_{jl} ───
    pairs = [(i, j) for i in range(dp) for j in range(i, dp)]
    ds2 = len(pairs)

    def basis_mat(idx):
        a, b = pairs[idx]
        M = np.zeros((dp, dp))
        if a == b:
            M[a, a] = 1.0
        else:
            M[a, b] = M[b, a] = 1.0 / np.sqrt(2)
        return M

    def to_coords(M):
        c = np.zeros(ds2)
        for idx, (a, b) in enumerate(pairs):
            c[idx] = M[a, a] if a == b else M[a, b] * np.sqrt(2)
        return c

    Rcirc = np.zeros((ds2, ds2))
    for col in range(ds2):
        hM = basis_mat(col)
        Rh = np.einsum('ijkl,jl->ik', R4, hM)
        Rcirc[:, col] = to_coords(0.5 * (Rh + Rh.T))

    # traceless projector
    tau = np.zeros(ds2)
    for i in range(dp):
        tau[pairs.index((i, i))] = 1.0
    tau /= np.linalg.norm(tau)
    Pr = np.eye(ds2) - np.outer(tau, tau)

    Rs20 = Pr @ Rcirc @ Pr
    Rs20 = 0.5 * (Rs20 + Rs20.T)
    ev, evec = np.linalg.eigh(Rs20)

    # drop the trace direction (exactly one zero coming from Pr)
    keep = np.abs(evec.T @ tau) < 1e-8
    ev_s20 = ev[keep]

    groups = []
    for v in sorted(set(np.round(ev_s20, 6))):
        mult = int(np.sum(np.abs(ev_s20 - v) < 1e-5))
        groups.append((float(v), mult))
    # merge numerically-equal groups
    merged = []
    for v, mlt in groups:
        if merged and abs(merged[-1][0] - v) < 1e-5:
            continue
        mult = int(np.sum(np.abs(ev_s20 - v) < 1e-5))
        merged.append((float(v), mult))

    out["dim_S2_0"] = int(np.sum(keep))
    out["Rcirc_spectrum"] = merged
    out["R4"] = R4
    out["Rs20"] = Rs20
    return out


# ══════════════════════════════════════════════════════════════════
#  Casimir on the adjoint (normalization anchor)
# ══════════════════════════════════════════════════════════════════

def casimir_adjoint(f, Bmat):
    """C₂ on the adjoint rep, in the normalization set by Bmat.
    With B the Killing form this is exactly 1.
    """
    m = f.shape[0]
    Binv = np.linalg.inv(Bmat)
    tot = np.zeros((m, m))
    for a in range(m):
        for b in range(m):
            ad_a = f[:, a, :]
            ad_b = f[:, b, :]
            tot += Binv[a, b] * (ad_a @ ad_b)
    ev = np.linalg.eigvalsh(tot)
    return float(np.mean(ev)), float(np.std(ev))


# ══════════════════════════════════════════════════════════════════
#  Casimir eigenvalues for su(n) irreps by Young diagram
# ══════════════════════════════════════════════════════════════════

def casimir_su_n(n, partition):
    """C₂ for the su(n) irrep with highest weight given by `partition`
    (a Young diagram λ₁ ≥ λ₂ ≥ … with at most n-1 rows),
    normalized so that C₂(adjoint) = 1.

    Standard formula (Killing-normalized):
        C₂(λ) = [ Σ_i λ_i(λ_i + n + 1 - 2i) - (Σλ_i)²/n ] / (2n)
    which gives C₂(adjoint) = C₂([2,1^{n-2}]) = 1.
    """
    lam = list(partition) + [0] * (n - len(partition))
    s = sum(lam)
    raw = sum(l * (l + n + 1 - 2 * (i + 1)) for i, l in enumerate(lam)) - s * s / n
    return raw / (2.0 * n)


def dim_su_n(n, partition):
    """Weyl dimension formula for su(n) irrep with the given Young diagram."""
    lam = list(partition) + [0] * (n - len(partition))
    num = den = 1.0
    for i in range(n):
        for j in range(i + 1, n):
            num *= (lam[i] - lam[j] + j - i)
            den *= (j - i)
    return int(round(num / den))


def enumerate_su_n_reps(n, max_boxes):
    """All Young diagrams with ≤ n-1 rows and ≤ max_boxes boxes."""
    out = []

    def rec(prefix, remaining, maxpart):
        if prefix:
            out.append(tuple(prefix))
        if len(prefix) >= n - 1:
            return
        for p in range(min(maxpart, remaining), 0, -1):
            rec(prefix + [p], remaining - p, p)

    rec([], max_boxes, max_boxes)
    return out
