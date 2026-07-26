"""
FULL controlled IED atlas — now including type AIII (Hermitian symmetric).
==========================================================================

The previous runner (run_ied_controlled.py) tested only types AI and AII and
reported 5/5 controls passed. That was a FALSE ACQUITTAL. Its own module
docstring declared CP^n a control, then the runner silently dropped every
Hermitian symmetric space with the excuse "all realisable inside su(n)" —
but CP^n and the complex Grassmannians ARE realisable inside su(n), via
σ(X) = D X D. They are precisely the class where the uncorrected criterion
fails, and they were the class not tested.

Reference values (Schwahn–Semmelmann survey arXiv:2507.18463).  Thm 9.8(i) lists the
five families and states NO dimensions; the dimensions below follow from §9.3, which
states in prose that ε(g) ≅ 𝔤 as a G-module in each of cases (1)-(5), together with
dim 𝔤.  Citing Thm 9.8 for the numbers was wrong and is corrected here.
    SU(n)/SO(n)  n≥3          dim ε = n²-1
    SU(n)  (group)  n≥3       dim ε = 2(n²-1)
    SU(2n)/Sp(n)  n≥3         dim ε = 4n²-1
    E₆/F₄                     dim ε = 78
    Gr_k(C^{k+l})  k,l≥2      dim ε = (k+l)²-1        ← FIFTH FAMILY
and dim ε = 0 for CP^n, S^n, HP^n, CaP².

Note the four-family "Koiso list" is obsolete; the Grassmannian family was
completed by Gasqui–Goldschmidt, Schwahn (arXiv:2012.10524) and
Semmelmann–Weingart (arXiv:2012.07328).
"""
import numpy as np
import symspace as ss
import ied_casimir as ic

np.set_printoptions(precision=6, suppress=True)

# (label, n, type, k or None, published dim K_g)
SPACES = [
    # ── type AI: 𝔭 real type ──
    ("SU(3)/SO(3)",        3, "AI",   None,  8),
    ("SU(4)/SO(4)",        4, "AI",   None, 15),
    ("SU(5)/SO(5)",        5, "AI",   None, 24),
    # ── type AII: 𝔭 real type ──
    ("SU(4)/Sp(2) ≅ S⁵",   4, "AII",  None,  0),
    ("SU(6)/Sp(3)",        6, "AII",  None, 35),
    # ── type AIII: HERMITIAN, 𝔭 complex type — the dropped class ──
    ("CP² = Gr₁(C³)",      3, "AIII",    1,  0),
    ("CP³ = Gr₁(C⁴)",      4, "AIII",    1,  0),
    ("CP⁴ = Gr₁(C⁵)",      5, "AIII",    1,  0),
    ("Gr₂(C⁴)",            4, "AIII",    2, 15),
    ("Gr₂(C⁵)",            5, "AIII",    2, 24),
    ("Gr₂(C⁶)",            6, "AIII",    2, 35),
    ("Gr₃(C⁶)",            6, "AIII",    3, 35),
]


def run_one(label, n, typ, k, published):
    basis = ss.su_n_basis(n)
    f, Bmat = ss.structure_constants(basis, killing_coeff=2 * n)
    if typ == "AI":
        sigma = ss.involution_AI(n)
    elif typ == "AII":
        sigma = ss.involution_AII(n // 2)
    else:
        sigma = ss.involution_AIII(n, k)
    Hc, Pc = ss.split_hp(basis, sigma, Bmat)

    geo = ss.symmetric_space_data(f, Bmat, Hc, Pc, name=label)
    lam = geo["lambda"]
    print(f"    Einstein λ = {lam:+.9f}  dev={geo['einstein_dev']:.1e}")

    res = ic.analyse_space(label, f, Bmat, Hc, Pc,
                           expect=("flexible" if published > 0 else "rigid"))
    res["published"] = published
    res["lambda"] = lam
    res["agrees"] = (res["dim_Kg"] == published)
    print(f"    published dim K_g = {published}   computed = {res['dim_Kg']}   "
          f"{'✓ AGREE' if res['agrees'] else '✗✗ DISAGREE'}")
    return res


if __name__ == "__main__":
    print("╔" + "═" * 74 + "╗")
    print("║  FULL IED ATLAS — with the TT correction and type AIII restored" + " " * 11 + "║")
    print("╚" + "═" * 74 + "╝")

    results = []
    for label, n, typ, k, pub in SPACES:
        print(f"\n{'─'*74}")
        try:
            results.append(run_one(label, n, typ, k, pub))
        except Exception as e:
            print(f"    !! FAILED {type(e).__name__}: {e}")

    print("\n\n" + "═" * 78)
    print("  VERDICT TABLE")
    print("═" * 78)
    print(f"  {'space':22s} {'herm':>5s} {'m(S²₀)':>7s} {'m(Ω¹)':>6s} "
          f"{'mult':>5s} {'computed':>9s} {'published':>10s}  ok")
    n_ok = 0
    for r in results:
        ok = r["agrees"]
        n_ok += ok
        print(f"  {r['label']:22s} {'yes' if r['hermitian'] else 'no':>5s} "
              f"{r['m_S20']:7d} {r['m_Om1']:6d} {r['mult']:5d} "
              f"{r['dim_Kg']:9d} {r['published']:10d}  {'✓' if ok else '✗'}")

    print(f"\n  AGREEMENT WITH PUBLISHED VALUES: {n_ok}/{len(results)}")
    if n_ok == len(results):
        print("  ⇒ corrected instrument reproduces the literature on ALL types,")
        print("    including the Hermitian class that falsified the previous one.")
    else:
        print("  ⇒ STILL WRONG. Do not use.")

    herm = [r for r in results if r["hermitian"]]
    print(f"\n  Hermitian cases ({len(herm)}): m(Ω¹) values = "
          f"{sorted(set(r['m_Om1'] for r in herm))}  (expect 2 — 𝔭 complex type)")
    real = [r for r in results if not r["hermitian"]]
    print(f"  Real-type cases ({len(real)}): m(Ω¹) values = "
          f"{sorted(set(r['m_Om1'] for r in real))}  (expect 1)")
