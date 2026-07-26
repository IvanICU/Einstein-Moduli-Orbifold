# This directory is intentionally empty

The five primary PDFs are not redistributed with this artifact — see `../../THIRD_PARTY.md`
for the licence reasoning. Run `../fetch_sources.sh` to populate it from arXiv, then

    python3 checks/check_citations_online.py

which verifies every SHA-256 recorded in `../citations.json` and re-locates every quotation
in the extracted text. `./verify.sh` runs the offline structural half of that check without
these files.
