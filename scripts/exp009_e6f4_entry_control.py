"""
EXP-009: ENTRY CONTROL for E₆/F₄ — validate the 𝔢₆ construction before using it.
=================================================================================

The corrected IED instrument (ied_casimir.analyse_space) reproduced published
dim K_g on 12/12 spaces of types AI, AII and AIII. Running it on the freshly
built compact 𝔢₆ with 𝔥 = 𝔣₄ is therefore a genuine test of the CONSTRUCTION,
not of the instrument: the answer is known independently to be

        dim K_g(E₆/F₄) = 78 = dim 𝔢₆ ,  multiplicity 1
        (Schwahn–Semmelmann survey arXiv:2507.18463 §9.3, Thm 9.8)

and the mechanism is known too:
        𝔭 = V₂₆ of F₄ ,  S²(V₂₆) = V₁ ⊕ V₂₆ ⊕ V₃₂₄ ,  so S²₀(𝔭) = V₂₆ ⊕ V₃₂₄
        adj(E₆)|_{F₄} = V₅₂ ⊕ V₂₆  ⇒  m_adj(S²₀𝔭) = 1
        𝔭 is of REAL type (𝔣₄ has no centre, E₆/F₄ is NOT Hermitian)
        ⇒ m_adj(Ω¹) = 1  ⇒  mult(ε) = 1 - 1 + 1 = 1  ⇒  dim K_g = 78

IF THIS FAILS, the 𝔢₆ construction is wrong and NO κ₃ number derived from it is
admissible. That is the whole point of running it first.

Also verifies the Einstein constant λ = +1/2, which is the same universal check
that caught the sign bug earlier in this program.
"""
import numpy as np

import artifact_paths as ap
import symspace as ss
import ied_casimir as ic

PATH = ap.cache("e6_compact.npz")


def main():
    if not PATH.exists():
        # regenerate rather than crash.  This consumer used to require that somebody had
        # run e6_compact.py by hand first; when the cache was cleaned, the control that
        # certifies dim K_g(E6/F4) = 78 silently stopped running.
        print(f"  {PATH.name} absent -- building the compact form first")
        import e6_compact
        e6_compact.build_and_cache(verbose=False)
        print()
    d = np.load(PATH)
    f, B, S = d["f"], d["B"], d["S"]
    dim = f.shape[0]
    print("=" * 74)
    print("EXP-009: E₆/F₄ entry control")
    print("=" * 74)
    print(f"  loaded 𝔢₆: dim {dim}, Killing eigenvalues in "
          f"[{np.linalg.eigvalsh(B).min():.3f}, {np.linalg.eigvalsh(B).max():.3f}]")

    # split into ±1 eigenspaces of σ and (-B)-orthonormalise, mirroring split_hp
    evals, evecs = np.linalg.eig(S)
    evals = np.real(evals)
    Hcols = np.real(evecs[:, evals > 0.5])
    Pcols = np.real(evecs[:, evals < -0.5])
    print(f"  σ eigenspaces: 𝔥 = {Hcols.shape[1]} (want 52), "
          f"𝔭 = {Pcols.shape[1]} (want 26)")
    assert Hcols.shape[1] == 52 and Pcols.shape[1] == 26

    def bortho(cols):
        G = cols.T @ (-B) @ cols
        L = np.linalg.cholesky(G)
        return cols @ np.linalg.inv(L).T

    Hc, Pc = bortho(Hcols), bortho(Pcols)

    geo = ss.symmetric_space_data(f, B, Hc, Pc, name="E6/F4")
    print(f"\n  [𝔭,𝔭]⊂𝔥 residual = {geo['symmetric_check_pp']:.2e}   "
          f"[𝔥,𝔭]⊂𝔭 residual = {geo['symmetric_check_hp']:.2e}")
    lam = geo["lambda"]
    print(f"  Einstein λ = {lam:+.9f} (want +0.5)  dev = {geo['einstein_dev']:.2e}  "
          f"{'✓' if abs(lam - 0.5) < 1e-8 else '✗✗ NORMALISATION BUG'}")

    # ── matrix-free Hom (the dense route is (26·350)² and (52·350)² → hours) ──
    import hom_fast as hf
    adP, adH, adS20, _ = ic.build_H_action(f, B, Hc, Pc) if False else \
        ic.build_H_action(f, Hc, Pc, B)
    dh = Hc.shape[1]
    rp = [adP[A] for A in range(dh)]
    rh = [adH[A] for A in range(dh)]
    rs = [adS20[A] for A in range(dh)]
    print(f"\n  dim S²₀(𝔭) = {adS20.shape[1]} (want 350 = 26·27/2 - 1)")

    n_p, _, g1 = hf.hom_dim_fast(rp, rs)
    n_h, _, g2 = hf.hom_dim_fast(rh, rs)
    q_p, _, g3 = hf.hom_dim_fast(rp, rp)
    q_h, _, g4 = hf.hom_dim_fast(rh, rp)
    m_S20, m_Om1 = n_p + n_h, q_p + q_h
    mult = max(m_S20 - m_Om1 + 1, 0)
    dim_Kg = f.shape[0] * mult

    print(f"  m_adj(S²₀𝔭) = {m_S20}   (Hom_H(𝔭,·)={n_p} gap {g1:.1e}, "
          f"Hom_H(𝔥,·)={n_h} gap {g2:.1e})")
    print(f"  m_adj(Ω¹)   = {m_Om1}   (End_H(𝔭)={q_p} gap {g3:.1e}, "
          f"Hom_H(𝔥,𝔭)={q_h} gap {g4:.1e})")
    print(f"  𝔭 is of {'COMPLEX type ⇒ Hermitian' if q_p >= 2 else 'REAL type'}"
          f"  (want real — 𝔣₄ has no centre)")
    print(f"  ⇒ mult(ε) = {m_S20} - {m_Om1} + 1 = {mult}   "
          f"dim K_g = 78×{mult} = {dim_Kg}")

    ok = (dim_Kg == 78 and mult == 1 and abs(lam - 0.5) < 1e-8 and q_p < 2)
    print("\n" + "=" * 74)
    print(f"  computed dim K_g = {dim_Kg}   published = 78 (= dim e6; survey sec 9.3: eps(g) = g as a G-module in all five families)  "
          f"{'✓ AGREE' if dim_Kg == 78 else '✗ DISAGREE'}")
    print("  " + ("ENTRY CONTROL PASSED — 𝔢₆ construction sound, κ₃ work may proceed"
                  if ok else
                  "ENTRY CONTROL FAILED — 𝔢₆ construction is WRONG, do not use it"))
    return ok


if __name__ == "__main__":
    main()
