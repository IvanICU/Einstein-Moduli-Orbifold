"""
Convert the Chevalley 𝔢₆ to the COMPACT real form (Weyl's unitary trick).
==========================================================================

WHY THIS IS NOT COSMETIC
e6_algebra.py builds a valid Lie algebra (Jacobi = 0 exactly, dim 78, 72 roots,
C₂(adj) = 1) but its Killing form has eigenvalues in [-24, +94]. A Chevalley
basis over R gives the SPLIT real form 𝔢₆₍₆₎, not the compact one.

The whole E₆/F₄ argument is:
    dim Hom(S³𝔢₆,𝔢₆) = 1  ⇒  κ₃(X) = c·p₂(X)·X ,  p₂(X) = -‖X‖²
    and on the COMPACT form ‖X‖² > 0 for every X ≠ 0, so κ₃ vanishes nowhere
    (if c ≠ 0) — hence the clean "point or everything" dichotomy.
On the SPLIT form the Killing form is indefinite: there exist nonzero X with
p₂(X) = 0 (the null cone), and κ₃ would vanish on a nontrivial cone. The
dichotomy is a statement about the compact form ONLY. Using the split form here
would silently poison the sign of c and the geometry of the zero set.

WEYL'S UNITARY TRICK
    𝔨 = span_R{ i·h_j ,  x_α - x_{-α} ,  i(x_α + x_{-α}) }   over α > 0
    dim = 6 + 36 + 36 = 78 ✓
Real structure constants in this basis; Killing form negative definite.
"""
import numpy as np

import artifact_paths as ap
from e6_algebra import (cartan_E6, roots_simple_coords, build_e6,
                        jacobi_residual, killing, build_sigma)


def compact_basis_transform(roots, dim, n=6, variant="B"):
    """Columns of T = compact basis vectors written in the split (Chevalley) basis.

    The compact real form is span_R{ i·h, e_α - f_α, i(e_α + f_α) } where
    [e_α, f_α] = +h_α.  My construction has [x_α, x_{-α}] = s·h_α, so which
    pairing of x_α, x_{-α} plays (e, f) DEPENDS ON s and is not something I will
    trust myself to get right by hand — an earlier attempt used the wrong one and
    produced complex structure constants and Jacobi residual 2.0.

      variant A:  x_α - x_{-α} ,  i(x_α + x_{-α})     [correct if f = +x_{-α}]
      variant B:  x_α + x_{-α} ,  i(x_α - x_{-α})     [correct if f = -x_{-α}]

    Both are generated and the caller keeps whichever yields REAL structure
    constants and a NEGATIVE DEFINITE Killing form. The machine decides.
    """
    ridx = {r: k for k, r in enumerate(roots)}
    pos = [r for r in roots if sum(r) > 0]
    assert len(pos) == 36, f"expected 36 positive roots, got {len(pos)}"
    sgn = -1.0 if variant == "A" else 1.0

    T = np.zeros((dim, dim), dtype=complex)
    col = 0
    for j in range(n):                       # i·h_j
        T[j, col] = 1j
        col += 1
    for r in pos:                            # x_α + sgn·x_{-α}
        neg = tuple(-v for v in r)
        T[n + ridx[r], col] = 1.0
        T[n + ridx[neg], col] = sgn
        col += 1
    for r in pos:                            # i(x_α - sgn·x_{-α})
        neg = tuple(-v for v in r)
        T[n + ridx[r], col] = 1j
        T[n + ridx[neg], col] = -sgn * 1j
        col += 1
    assert col == dim
    return T


def transform_structure_constants(f, T):
    """f_new[c,a,b] = Σ (T^{-1})[c,k] f[k,i,j] T[i,a] T[j,b]

    Contracted in THREE STAGES, not as one 5-index einsum. A single
    einsum('ck,kij,ia,jb->cab', ...) without optimize=True is evaluated naively
    at dim^5 = 78^5 ≈ 2.9e9 in the einsum interpreter and effectively hangs.
    Each stage below is dim^4 ≈ 3.7e7 and BLAS-backed.
    """
    Tinv = np.linalg.inv(T)
    fc = f.astype(complex)
    t1 = np.einsum('kij,ia->kaj', fc, T, optimize=True)
    t2 = np.einsum('kaj,jb->kab', t1, T, optimize=True)
    return np.einsum('ck,kab->cab', Tinv, t2, optimize=True)


def build_compact_e6(verbose=True):
    """Search (orientation, s, variant) for the combination giving a genuine
    COMPACT real form: real structure constants, Jacobi = 0, Killing negative
    definite. Nothing here is taken on trust — every candidate is tested."""
    A = cartan_E6()
    for orientation in ("lower", "upper"):
        for s in (-1, 1):
            A_, roots, f = build_e6(orientation, s)
            if jacobi_residual(f) > 1e-8:
                continue                      # not even a Lie algebra
            dim = f.shape[0]
            for variant in ("B", "A"):
                T = compact_basis_transform(roots, dim, variant=variant)
                fc = transform_structure_constants(f, T)
                imag = float(np.max(np.abs(fc.imag)))
                fcr = fc.real
                if imag > 1e-9:
                    if verbose:
                        print(f"    orient={orientation} s={s:+d} variant={variant}: "
                              f"max|Im| = {imag:.2e}  → rejected (not real)")
                    continue
                ev = np.linalg.eigvalsh(killing(fcr))
                if verbose:
                    print(f"    orient={orientation} s={s:+d} variant={variant}: "
                          f"real ✓  Killing ∈ [{ev.min():.2f}, {ev.max():.2f}]  "
                          f"{'← COMPACT' if ev.max() < -1e-9 else '→ rejected (indefinite)'}")
                if ev.max() < -1e-9:
                    return A, roots, f, fcr, T, imag, orientation, s, variant
    raise RuntimeError("no (orientation, s, variant) gave a compact real form")


def build_and_cache(verbose=True):
    """Build the compact form, verify it, and write the cache exp009 reads.

    WHY THIS IS A FUNCTION.  It used to exist only inside `if __name__ ==
    '__main__'`, so the only way to produce `e6_compact.npz` was to run this file by
    hand -- and `exp009_e6f4_entry_control.py` simply crashed if nobody had.  That is
    the same producer/consumer break that the dead /tmp path caused, one level up:
    the path was fixed and the ORDERING was still implicit.  Now the consumer can
    regenerate its own input.
    """
    print("=" * 74)
    print("Compact real form of 𝔢₆ via Weyl's unitary trick")
    print("=" * 74)

    print("  searching (orientation, s, variant) for a genuine compact form:")
    A, roots, f_split, f, T, imag, orientation, s, variant = build_compact_e6()
    dim = f.shape[0]
    print(f"\n  SELECTED: orientation={orientation}, s={s:+d}, variant={variant}")
    print(f"  max |Im(structure constants)| after transform = {imag:.2e}  "
          f"{'✓ real' if imag < 1e-9 else '✗ NOT REAL — basis is wrong'}")

    jr = jacobi_residual(f)
    print(f"  Jacobi residual (compact basis) = {jr:.2e} "
          f"{'✓' if jr < 1e-8 else '✗'}")

    B = killing(f)
    ev = np.linalg.eigvalsh(B)
    neg_def = ev.max() < -1e-9
    print(f"  Killing eigenvalues: [{ev.min():.4f}, {ev.max():.4f}]   "
          f"{'✓ NEGATIVE DEFINITE ⇒ COMPACT FORM' if neg_def else '✗ still not compact'}")
    print(f"  all eigenvalues equal? spread = {ev.max()-ev.min():.2e}  "
          f"(B = 2h∨·(·,·) with h∨ = 12 ⇒ expect -48 on an orthonormal-ish basis)")

    Binv = np.linalg.inv(B)
    tot = np.zeros((dim, dim))
    for a in range(dim):
        for b in range(dim):
            if abs(Binv[a, b]) > 1e-14:
                tot += Binv[a, b] * (f[:, a, :] @ f[:, b, :])
    cev = np.linalg.eigvalsh(tot)
    print(f"  C₂(adjoint) = {cev.mean():.9f} ± {cev.std():.1e}  (want 1) "
          f"{'✓' if abs(cev.mean()-1) < 1e-8 else '✗'}")

    # the involution, transported to the compact basis
    S_split = build_sigma(A, roots, f_split, dim)
    Tinv = np.linalg.inv(T)
    S = (Tinv @ S_split.astype(complex) @ T)
    s_imag = float(np.max(np.abs(S.imag)))
    S = S.real
    print(f"\n  σ in compact basis: max|Im| = {s_imag:.2e}  "
          f"{'✓' if s_imag < 1e-9 else '✗'}")
    lhs = np.einsum('dc,cab->dab', S, f, optimize=True)
    _r1 = np.einsum('dij,ia->daj', f, S, optimize=True)
    rhs = np.einsum('daj,jb->dab', _r1, S, optimize=True)
    print(f"  σ automorphism residual = {np.max(np.abs(lhs-rhs)):.2e}")
    evs = np.linalg.eigvals(S).real
    dp, dm = int(np.sum(evs > 0)), int(np.sum(evs < 0))
    print(f"  σ eigenspaces: +1 → {dp} (𝔣₄, want 52), -1 → {dm} (𝔭, want 26)  "
          f"{'✓' if (dp,dm)==(52,26) else '✗'}")

    # σ must be ORTHOGONAL wrt the Killing form (it is an automorphism)
    print(f"  σ preserves B? residual = {np.max(np.abs(S.T @ B @ S - B)):.2e}")

    ok = (imag < 1e-9 and jr < 1e-8 and neg_def
          and abs(cev.mean()-1) < 1e-8 and (dp, dm) == (52, 26))
    print("\n" + "=" * 74)
    print(f"  {'COMPACT 𝔢₆ + E₆/F₄ SPLITTING VERIFIED' if ok else 'FAILED — do not use'}")
    if ok:
        np.savez(ap.cache("e6_compact.npz"),
                 f=f, B=B, S=S, roots=np.array(roots), A=A)
        print(f"  saved → {ap.cache('e6_compact.npz')}")
        print("""
  NEXT: run the CORRECTED IED instrument (ied_casimir.analyse_space) on this
  𝔤 = 𝔢₆ with 𝔥 = 𝔣₄, 𝔭 = 26-dim. ENTRY CONTROL: it must return
  m_adj(S²₀𝔭) - m_adj(Ω¹) + 1 = 1 and dim K_g = 78. If it does not, the 𝔢₆
  construction is wrong and no κ₃ number derived from it is admissible.""")


if __name__ == "__main__":
    build_and_cache()
