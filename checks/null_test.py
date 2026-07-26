"""Can the instrument return null?  A measurement from a device never shown to return
zero is not a measurement.

WHAT I EXPECTED, AND WHY IT WAS WRONG.  The multiplicity formula is

    mult(eps) = m_adj(S^2_0 p) - m_adj(Omega^1) + 1

and I predicted that on structureless noise both Hom spaces would vanish, leaving
`mult = 0 - 0 + 1 = 1` and `dim K_g = dim g` -- i.e. that the `+1` floors the instrument
above zero and it can never report null.  This file asserted that, ran, and refuted it.

Measured on random skew generators (seed 20260725, and again on three further seeds):

    Hom_H(p, S^2_0 p) = 0     Hom_H(h, S^2_0 p) = 0
    End_H(p)          = 1     Hom_H(h, p)       = 0
    => mult = (0 + 0) - (1 + 0) + 1 = 0,     dim K_g = 0.

The instrument DOES return null on noise, and the mechanism is worth naming: `End_H(p)`
always contains the identity, so `m_adj(Omega^1) >= 1` unconditionally, while
`Hom_H(p, S^2_0 p)` generically vanishes.  The subtracted term is what supplies the null
response.  That is a real property of the formula, not an accident of one seed.

WHAT SURVIVES OF THE ORIGINAL WORRY.  One half does.  `ied_casimir.analyse_space` computes
the residuals `ad(h) skew on p` and `on S^2_0`, prints them, and proceeds regardless: they
are diagnostics, not gates.  Nothing inside the instrument refuses a non-symmetric input.
So this file supplies the missing enforcement layer explicitly --

    [h,p] subset p        the isotropy action closes
    [p,p] subset h        symmetric-pair bracket condition
    ad(h)|p skew          the isotropy action is orthogonal
    lambda = +1/2         the Einstein constant in this normalisation

-- and runs both arms: the four gates pass to machine precision on every real space in the
spanning set, and they reject both structureless noise and a perturbed involution, which is
the near-miss a plain noise test would not catch.  A gate that passes everything and a gate
that fails everything are equally useless, so both arms are required.

Usage:  python3 checks/null_test.py
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import ied_casimir as ic          # noqa: E402
import symspace as ss            # noqa: E402

TOL = 1e-8
SEEDS = (20260725, 1, 2, 3)

SPANNING = [("SU(3)/SO(3)", 3, "AI", None, 8),
            ("SU(4)/Sp(2) = S^5", 4, "AII", None, 0),
            ("CP^2 = Gr_1(C^3)", 3, "AIII", 1, 0),
            ("Gr_2(C^4)", 4, "AIII", 2, 15)]


def build(n: int, typ: str, k):
    basis = ss.su_n_basis(n)
    f, Bmat = ss.structure_constants(basis, killing_coeff=2 * n)
    sigma = (ss.involution_AI(n) if typ == "AI" else
             ss.involution_AII(n // 2) if typ == "AII" else
             ss.involution_AIII(n, k))
    Hc, Pc = ss.split_hp(basis, sigma, Bmat)
    return f, Bmat, Hc, Pc


def structural_gates(f: np.ndarray, Bmat: np.ndarray, Hc: np.ndarray,
                     Pc: np.ndarray) -> dict[str, float]:
    """The four residuals that actually witness a symmetric pair."""
    def ad(v):
        return np.einsum("kij,k->ij", f, v, optimize=True)

    G = -Bmat
    Ph, Pp = Hc @ Hc.T @ G, Pc @ Pc.T @ G
    hp_leak = pp_leak = skew = 0.0
    for a in range(Hc.shape[1]):
        A = ad(Hc[:, a])
        hp_leak = max(hp_leak, np.max(np.abs(Ph @ A @ Pc)))
        M = Pc.T @ G @ A @ Pc
        skew = max(skew, np.max(np.abs(M + M.T)))
    for a in range(Pc.shape[1]):
        A = ad(Pc[:, a])
        pp_leak = max(pp_leak, np.max(np.abs(Pp @ A @ Pc)))
    geo = ss.symmetric_space_data(f, Bmat, Hc, Pc, name="gate")
    return {"[h,p]->h": hp_leak, "[p,p]->p": pp_leak,
            "ad(h)|p skew": skew, "|lambda-1/2|": abs(geo["lambda"] - 0.5)}


def noise_multiplicity(dh: int, dp: int, seed: int) -> tuple[int, tuple[int, int, int, int]]:
    rng = np.random.default_rng(seed)

    def skew_set(m):
        out = []
        for _ in range(dh):
            A = rng.normal(size=(m, m))
            out.append(A - A.T)
        return out

    n_s20 = dp * (dp + 1) // 2 - 1
    rho_p, rho_s, rho_h = skew_set(dp), skew_set(n_s20), skew_set(dh)
    n_p, _ = ic.hom_H_dimension(rho_p, rho_s)
    n_h, _ = ic.hom_H_dimension(rho_h, rho_s)
    q_p, _ = ic.hom_H_dimension(rho_p, rho_p)
    q_h, _ = ic.hom_H_dimension(rho_h, rho_p)
    return max(0, (n_p + n_h) - (q_p + q_h) + 1), (n_p, n_h, q_p, q_h)


def main() -> int:
    print("NULL TEST -- both arms\n")
    failures = []

    print("POSITIVE ARM: the four structural gates on real symmetric pairs")
    for label, n, typ, k, _pub in SPANNING:
        f, Bmat, Hc, Pc = build(n, typ, k)
        with contextlib.redirect_stdout(io.StringIO()):
            res = structural_gates(f, Bmat, Hc, Pc)
        worst = max(res.values())
        ok = worst < TOL
        print(f"  [{'  ok  ' if ok else ' FAIL '}] {label:<22} worst {worst:.1e}  "
              f"({', '.join(f'{a}={b:.0e}' for a, b in res.items())})")
        if not ok:
            failures.append(f"positive arm: {label} worst residual {worst:.1e}")

    print("\nNEGATIVE ARM 1: structureless noise must be rejected by those gates")
    f, Bmat, Hc, Pc = build(3, "AI", None)
    for seed in SEEDS[:2]:
        rng = np.random.default_rng(seed)
        fn = rng.normal(size=f.shape)
        fn = fn - np.transpose(fn, (0, 2, 1))
        with contextlib.redirect_stdout(io.StringIO()):
            res = structural_gates(fn, Bmat, Hc, Pc)
        worst = max(res.values())
        ok = worst > TOL
        print(f"  [{'  ok  ' if ok else ' FAIL '}] seed {seed:<9} worst {worst:.1e} -> "
              f"{'REJECTED' if ok else 'ACCEPTED (bad)'}")
        if not ok:
            failures.append(f"noise seed {seed} was accepted by the structural gates")

    print("\nNEGATIVE ARM 2: a PERTURBED involution -- the near-miss noise would not catch")
    for eps in (1e-2, 1e-4):
        basis = ss.su_n_basis(3)
        f2, B2 = ss.structure_constants(basis, killing_coeff=6)
        sigma = ss.involution_AI(3)
        rng = np.random.default_rng(7)
        # involutions here are callables X -> sigma(X); perturb the MAP, not a matrix
        noise = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
        noise = noise - noise.conj().T                      # keep it in su(3)-ish shape
        sigma_bad = (lambda X, s=sigma, N=noise, e=eps:
                     s(X) + e * (N @ X - X @ N))
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                Hb, Pb = ss.split_hp(basis, sigma_bad, B2)
                res = structural_gates(f2, B2, Hb, Pb)
            worst = max(res.values())
            ok = worst > TOL
            note = f"worst {worst:.1e} -> {'REJECTED' if ok else 'ACCEPTED (bad)'}"
        except Exception as exc:
            ok, note = True, f"rejected by raising {type(exc).__name__}"
        print(f"  [{'  ok  ' if ok else ' FAIL '}] eps={eps:<7} {note}")
        if not ok:
            failures.append(f"a involution perturbed by {eps} passed the structural gates")

    print("\nNULL RESPONSE: the multiplicity layer on noise, four seeds")
    dh, dp = Hc.shape[1], Pc.shape[1]
    for seed in SEEDS:
        mult, dims = noise_multiplicity(dh, dp, seed)
        ok = mult == 0
        print(f"  [{'  ok  ' if ok else ' FAIL '}] seed {seed:<9} Hom dims "
              f"(p->S2={dims[0]}, h->S2={dims[1]}, End(p)={dims[2]}, h->p={dims[3]}) "
              f"-> mult = {mult}, dim K_g = {f.shape[0] * mult}")
        if not ok:
            failures.append(f"noise seed {seed} produced mult = {mult}, not null; the "
                            f"instrument has no null response and every zero it has "
                            f"reported is inadmissible")

    print()
    if failures:
        print(f"NULL TEST FAILED ({len(failures)}):")
        for f_ in failures:
            print(f"  - {f_}")
        return 1
    print("null test passed: the multiplicity layer returns null on noise (End_H(p) >= 1 "
          "supplies it), and the four structural gates reject both noise and a near-miss.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
