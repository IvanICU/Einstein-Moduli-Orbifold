#!/usr/bin/env bash
# Fetch the primary sources.  OPTIONAL, and the only step in this artifact that touches
# the network -- ./verify.sh runs fully offline without it.
#
# The PDFs are NOT redistributed here.  arXiv's non-exclusive distribution licence does
# not grant a third party redistribution rights, and several sources in the original
# research repository are journal-copyright (Fujiki-Schumacher, Kerekjarto, DeTurck-Kazdan,
# Engelking).  So this artifact ships the SHA-256 of each PDF, the exact extraction
# command, and short verbatim quotations -- and this script gets you the files themselves
# from arXiv, after which `python3 checks/check_citations_online.py` verifies every hash
# and re-locates every quotation in the text.
#
# Usage:  ./sources/fetch_sources.sh
set -uo pipefail
cd "$(dirname "$0")"
mkdir -p pdf

get () {  # get <arxiv-id> <local-name>
  if [ -s "pdf/$2" ]; then echo "  have  $2"; return; fi
  echo "  fetch $2  (arXiv:$1)"
  curl -fsSL --retry 3 -A "obstruction-atlas-artifact/1.0" \
       -o "pdf/$2" "https://arxiv.org/pdf/$1" \
    || echo "    FAILED -- fetch https://arxiv.org/abs/$1 by hand into pdf/$2"
}

get 2507.18463  survey.pdf
get math/0411469 vakil_murphy.pdf
get 2606.04501  nagy_2606.04501.pdf
get 2412.08770  2412.08770.pdf
get 2102.07168  2102.07168.pdf

echo
echo "now verify:  python3 checks/check_citations_online.py"
