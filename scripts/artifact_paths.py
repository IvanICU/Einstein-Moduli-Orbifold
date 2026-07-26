"""Every writable path in this artifact resolves here, and nowhere else.

WHY THIS FILE EXISTS.  In the source repository three scripts hard-coded the same
absolute path into a temporary per-session scratch directory:

    /tmp/<a per-session scratch directory, long since reclaimed>/e6_compact.npz

`e6_algebra.py` and `e6_compact.py` wrote there, `exp009_e6f4_entry_control.py` read
from there.  When that directory was reclaimed, the producer/consumer pair broke at
both ends, and the entry control certifying `dim K_g(E6/F4) = 78` stopped running --
silently, because nobody re-ran it.  The bug was not the path; the bug was that the
path was written down three times.  So it is written down once, here.

TWO INVARIANTS, both enforced by code rather than by convention:

1. FREEZE THE REFERENCE.  `reference/` holds the outputs this artifact publishes.
   `writable(p)` refuses any path inside it.  A reader's own run goes to
   `out/<name>.LOCAL.<ext>` via `local_out()`, so re-running can never destroy the
   number a reader came to check.  `checks/falsify.py` plants a write into
   `reference/` and fails the build if it is permitted.

2. NO ABSOLUTE PATHS ANYWHERE ELSE.  Everything is relative to this file's parent,
   so the artifact runs from any directory, under any username, on any machine.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CACHE = Path(os.environ.get("ATLAS_CACHE", ROOT / "_cache"))
REFERENCE = ROOT / "reference"
OUT = Path(os.environ.get("ATLAS_OUT", ROOT / "out"))
LEDGER = ROOT / "ledger"
SOURCES = ROOT / "sources"


class FrozenReference(PermissionError):
    """Raised on any attempt to write inside reference/."""


def _under(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def writable(p: str | Path) -> Path:
    """Return `p`, creating its parent -- unless `p` is inside the frozen reference."""
    p = Path(p)
    if _under(p, REFERENCE):
        raise FrozenReference(
            f"{p} is inside reference/, which is the published record. "
            f"Write to out/ via local_out() instead."
        )
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def cache(name: str) -> Path:
    """A writable intermediate (a cached algebra, a solver warm start)."""
    return writable(CACHE / name)


def reference(name: str) -> Path:
    """A published output, for reading only."""
    return REFERENCE / name


def local_out(name: str) -> Path:
    """`foo.txt` -> `out/foo.LOCAL.txt`.  Where a reader's own run lands."""
    p = Path(name)
    return writable(OUT / f"{p.stem}.LOCAL{p.suffix}")
