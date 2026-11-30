#!/usr/bin/env bash
# Regenerate results.json (run from this folder). Needs python3 with mpmath, sympy and
# python-sat, git, curl, a C/C++ compiler, and a few GB of free disk for the temporary proofs.
# Wall time on the shared 4-core container used here: see results.json (about 40 minutes,
# almost all of it the optional symmetry-free run; set VARIANTS=sbp to skip it).
set -euo pipefail
TOOLS="${TOOLS:-./tools}"
WORK="${WORK:-$(mktemp -d)}"
DATA="$WORK/data"
VARIANTS="${VARIANTS:-sbp,plain}"
[ -x "$TOOLS/cadical/build/cadical" ] && [ -x "$TOOLS/drat-trim/drat-trim" ] || bash build_tools.sh "$TOOLS"
bash fetch_data.sh "$DATA"
python3 -I verify_unit_distance.py "$DATA/parts_v509e2442.vtx" data/parts_v509e2442.edges > "$WORK/exact509.json"
python3 -I verify_unit_distance.py "$DATA/heule_510.vtx" data/heule_510.edges --ref-edge "$DATA/heule_510.edge" > "$WORK/exact510.json"
python3 -I verify_g449.py "$DATA/G449.k21" data/G449.edges "$DATA/G449.s6" > "$WORK/exact449.json"
python3 -I crosscheck_sympy.py "$DATA/parts_v509e2442.vtx" data/parts_v509e2442.edges > "$WORK/sympy509.json"
python3 -I loophole_demo.py "$DATA/parts_v509e2442.vtx" > "$WORK/loophole.json"
python3 -I five_colouring.py data/parts_v509e2442.edges parts509 > "$WORK/col509.json"
python3 -I five_colouring.py data/heule_510.edges heule510 > "$WORK/col510.json"
python3 -I sat_pipeline.py data/parts_v509e2442.edges parts509 --cadical "$TOOLS/cadical/build/cadical" \
  --drat-trim "$TOOLS/drat-trim/drat-trim" --variants "$VARIANTS" --workdir "$WORK" > "$WORK/sat509.json"
python3 -I sat_pipeline.py data/heule_510.edges heule510 --cadical "$TOOLS/cadical/build/cadical" \
  --drat-trim "$TOOLS/drat-trim/drat-trim" --variants sbp --workdir "$WORK" > "$WORK/sat510.json"
rm -f "${WORK:?}"/*.cnf
python3 -I collect_results.py "$WORK" results.json
