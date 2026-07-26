#!/usr/bin/env bash
# THE HANDLE.  One command.  No network, no GPU, no credentials, no database.
#
#   ./verify.sh              fifteen checks, spanning subset of the atlas (~30 s wall)
#   ./verify.sh --full       re-derive all 12 atlas rows                 (~2-5 min wall)
#   ./verify.sh --falsify    additionally plant a violation of every check and
#                            confirm each one fires  (a suite that has never failed
#                            proves nothing)
#
# Needs: python3 with numpy and scipy.  Pinned versions are in requirements.lock and
# printed by check C1, which reports the DIFFERENCE from the pinned environment rather
# than hiding it -- the numbers you see are the ones your machine produces.
#
# Writes only to out/.  reference/ is frozen in code (scripts/artifact_paths.py) and
# check C8 proves the freeze fires, so running this cannot destroy what you came to check.
set -uo pipefail
cd "$(dirname "$0")"

# do not litter the artifact with bytecode caches when a reader runs the handle
export PYTHONDONTWRITEBYTECODE=1

PY="${PYTHON:-python3}"
command -v "$PY" >/dev/null || { echo "no python3 on PATH; set PYTHON=..."; exit 2; }

ARGS=(); FALSIFY=0
for a in "$@"; do
  case "$a" in
    --falsify) FALSIFY=1 ;;
    *) ARGS+=("$a") ;;
  esac
done

mkdir -p out
"$PY" checks/check_all.py "${ARGS[@]+"${ARGS[@]}"}" 2>&1 | tee out/verify.LOCAL.log
rc=${PIPESTATUS[0]}

if [ "$FALSIFY" = 1 ]; then
  echo
  "$PY" checks/falsify.py 2>&1 | tee out/falsify.LOCAL.log
  frc=${PIPESTATUS[0]}
  [ "$frc" -ne 0 ] && rc=$frc
fi

echo
if [ "$rc" -eq 0 ]; then
  echo "VERIFIED.  Transcript in out/verify.LOCAL.log"
  echo "Read paper/atlas.pdf next; its section 0 states where this fails."
else
  echo "FAILED -- see above.  This is the intended behaviour when something has drifted;"
  echo "the failing check names what, and LIMITS.md lists the defects already known."
fi
exit "$rc"
