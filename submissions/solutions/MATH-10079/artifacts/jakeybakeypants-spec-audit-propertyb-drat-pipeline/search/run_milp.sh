#!/usr/bin/env bash
# The integer-program runs of the record attempt, with the wall-clock limits that were used.
# Usage (from the artifact folder): bash search/run_milp.sh <workdir>
# Writes search/results/gadget_cover.jsonl and search/results/core_cover.jsonl; every
# incumbent hypergraph is passed through property_b_certify.py (needs PROPB_TOOLS).
set -euo pipefail
W="${1:?workdir}"; R=search/results; mkdir -p "$W/gad" "$W/core" "$R"
one() { # prefix -> one JSON line with the certifier's verdict on the incumbent
  python3 - "$1" <<'PY'
import json, os, subprocess, sys
p = sys.argv[1]; d = json.load(open(p + ".json"))
if os.path.exists(p + ".txt"):
    r = subprocess.run([sys.executable, "property_b_certify.py", p + ".txt", "--n", "5", "--out", p + "_cert"], capture_output=True, text=True)
    d["incumbent_certify_verdict"] = r.stdout.strip()
d.pop("incumbent_D", None) if len(json.dumps(d.get("incumbent_D", ""))) > 400 else None
print(json.dumps(d))
PY
}
: > $R/gadget_cover.jsonl
for cfg in "8 3 120" "9 3 300" "10 3 900" "8 2 120" "9 2 300"; do set -- $cfg
  python3 search/gadget_cover.py $1 $2 $3 "$W/gad/w$1k$2" > /dev/null; one "$W/gad/w$1k$2" >> $R/gadget_cover.jsonl; done
for cfg in "5 10" "5 11" "5 12" "5 13" "4 10" "4 11" "4 12" "4 13" "3 10" "3 11" "3 12" "3 13" "2 10" "2 11" "2 12" "2 13" "6 12" "6 13"; do set -- $cfg
  D=$(python3 -c "print(';'.join(f'{2*i},{2*i+1}' for i in range($1)))")
  python3 search/gadget_cover.py $2 3 90 "$W/gad/fix_p$1_w$2" "$D" > /dev/null; one "$W/gad/fix_p$1_w$2" >> $R/gadget_cover.jsonl; done
: > $R/core_cover.jsonl
for cfg in "fano168 8 120" "fano168 9 300" "fano168 10 900" "fano168 11 1200" "fano168 12 1200" "fano21 10 600" \
           "tri6 10 400" "tri6 12 600" "s5on55 7 600" "aglon55 7 900" "s5on55 8 900" "z5on55 7 900" "fano2 3 600" "fanopl 3 600"; do set -- $cfg
  python3 search/core_cover.py $1 $2 $3 "$W/core/$1_w$2" > /dev/null; one "$W/core/$1_w$2" >> $R/core_cover.jsonl; done
