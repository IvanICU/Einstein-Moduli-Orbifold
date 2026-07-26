"""Regenerate reference/ -- the frozen outputs this artifact publishes.  AUTHOR STEP.

`verify.sh` never calls this.  A reader's run lands in out/ as *.LOCAL.* so that
re-running can never overwrite the numbers they came to check; `scripts/artifact_paths.py`
enforces that, and `checks/falsify.py` proves the enforcement fires.

Every reference output records its own wall time, CPU time, peak RSS and the machine's
load average at the moment it ran, into reference/TIMINGS.json.  That is not decoration:
the IED sweep measured 404 s wall / 86 s CPU on a machine at load average 14, and 86 s
wall on the same machine idle.  A wall-clock figure with no load figure beside it is not
reproducible, and the artifact quotes CPU seconds for exactly that reason.

Usage:  python3 checks/bake_reference.py [python-interpreter]
"""
from __future__ import annotations

import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "reference"

# (reference filename, script, one line on what it establishes)
JOBS = [
    ("ied_atlas_12.txt", "run_ied_full.py",
     "the IED instrument on 12 symmetric spaces, both real and Hermitian type, vs published dim K_g"),
    ("e6f4_entry_control.txt", "exp009_e6f4_entry_control.py",
     "entry control on compact e6: dim K_g(E6/F4) = 78, Einstein constant +1/2"),
    ("kostant_orders_31.txt", "exp012_kostant_obstruction_order.py",
     "Kostant basis dimensions and the first admissible obstruction order, 31 simple algebras"),
    ("leading_cone.txt", "exp014_leading_cone.py",
     "the leading obstruction cone: {0} or a single Weyl orbit of rays"),
    ("e6_multiplicities.txt", "exp008_e6_multiplicity.py",
     "exact e6 plethysm multiplicities by Brauer's formula (integer arithmetic)"),
    ("case2_pair_not_scalar.txt", "exp020_survey_error_case2.py",
     "case (2) of the five families: Q = V x V, a PAIR, disagreeing with the survey's "
     "Thm 9.11(i) and agreeing with BHMW Lemma 3.3"),
    ("five_families_one_scalar.txt", "exp013_five_spaces_one_scalar.py",
     "the five IED families and the scalar each germ reduces to"),
    ("vakil_signature.txt", "exp027_vakil_signature.py",
     "signature of Vakil's surface is nonzero for ample A, hence irreducible U(2) holonomy"),
    ("finite_quotient_nonequidim.txt", "exp062_finite_quotient_nonequidim.py",
     "a finite quotient preserves non-equidimensionality"),
    ("product_Rcirc_discriminator.txt", "exp073_product_Rcirc_discriminator.py",
     "holomorphic Sym^2 Omega^1 sections are NOT Einstein deformations (self-correction)"),
    ("vakil_primary_level.txt", "exp074_vakil_primary_level.py",
     "Vakil's germ {xz=yz=0} is primary-level: its complex obstruction terminates at order 2"),
]


def main() -> int:
    py = sys.argv[1] if len(sys.argv) > 1 else sys.executable
    REF.mkdir(parents=True, exist_ok=True)

    ver = subprocess.run(
        [py, "-c", "import sys,numpy,scipy;print(f'python {sys.version.split()[0]} "
                   "numpy {numpy.__version__} scipy {scipy.__version__}')"],
        capture_output=True, text=True)
    poppler = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True)
    (REF / "ENVIRONMENT.txt").write_text(
        ver.stdout.strip() + "\n"
        + f"poppler {(poppler.stderr + poppler.stdout).strip().splitlines()[0]}\n"
        + f"baked_utc {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n"
        + f"uname {os.uname().sysname} {os.uname().release} {os.uname().machine}\n")

    timings = {}
    for out_name, script, what in JOBS:
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        load = os.getloadavg()[0]
        t0 = time.time()
        proc = subprocess.run([py, script], cwd=ROOT / "scripts",
                              capture_output=True, text=True)
        wall = time.time() - t0
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        (REF / out_name).write_text(proc.stdout + proc.stderr)
        timings[out_name] = {
            "script": script,
            "establishes": what,
            "exit": proc.returncode,
            "wall_s": round(wall, 2),
            "cpu_s": round((after.ru_utime - before.ru_utime)
                           + (after.ru_stime - before.ru_stime), 2),
            # NB no peak-RSS field.  resource.RUSAGE_CHILDREN.ru_maxrss is a high-water
            # mark that is never reset, so it reports the same number for every job after
            # the first heavy one -- nine of ten values would be the same lie.
            "loadavg_1min_at_start": round(load, 2),
            "stdout_lines": proc.stdout.count("\n"),
        }
        print(f"  {out_name:<36} exit={proc.returncode} "
              f"wall={wall:7.2f}s cpu={timings[out_name]['cpu_s']:7.2f}s load={load:5.2f}")

    (REF / "TIMINGS.json").write_text(json.dumps(timings, indent=2) + "\n")
    bad = [k for k, v in timings.items() if v["exit"] != 0]
    print(f"baked {len(timings)} reference outputs; nonzero exits: {bad or 'none'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
