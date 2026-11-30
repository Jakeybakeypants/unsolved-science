#!/usr/bin/env bash
# Reproduces everything in this folder.  Run from this folder:
#   ./build_tools.sh /some/empty/dir && PROPB_TOOLS=/some/empty/dir ./run_all.sh [certify|search]
# "certify" (default): the three reference certificates, about 10 seconds.
# "search": the record attempt; the time limits below are wall-clock per run and add up to
#           roughly an hour and a half on two cores (they were run on a shared, heavily
#           loaded 4-core machine; a time-limited integer program can stop at a different
#           bound on another machine, the exhaustive C searches cannot).
set -euo pipefail
cd "$(dirname "$0")"
: "${PROPB_TOOLS:?set PROPB_TOOLS to the directory made by build_tools.sh}"
mode="${1:-certify}"
python3 make_examples.py
# hypergraphs/oeis_a392185_4u_23.txt is https://oeis.org/A392185/a392185_2.txt, unchanged
echo "aaa977d0e33727ef91b7431fad4db748db60908669db6a05514be0dace5c23a5  hypergraphs/oeis_a392185_4u_23.txt" | sha256sum -c -
python3 property_b_certify.py hypergraphs/fano_3u_7.txt           --n 3 --out certificates/fano_3u_7           --critical
python3 property_b_certify.py hypergraphs/oeis_a392185_4u_23.txt  --n 4 --out certificates/oeis_a392185_4u_23  --critical
python3 property_b_certify.py hypergraphs/aht_5u_51.txt           --n 5 --out certificates/aht_5u_51           --critical
if [ "$mode" = search ]; then
  W="$(mktemp -d)"; R=search/results; mkdir -p "$R"
  for p in cyclic_exhaust orbit_cover exchange cover_search; do gcc -O2 -o "$W/$p" search/$p.c; done
  # 1. every rotation-invariant hypergraph on Z_v with at most 50 edges, v = 11..25
  : > $R/cyclic_exhaust.jsonl
  for v in $(seq 11 25); do "$W/cyclic_exhaust" $v | head -1 >> $R/cyclic_exhaust.jsonl; done
  "$W/cyclic_exhaust" 11 66 | head -1 >> $R/cyclic_exhaust.jsonl     # control: the two cyclic S(4,5,11) appear at 66 edges
  # 2. other symmetry groups, exact branch-and-bound over orbits (budget 50 edges)
  # (the committed file used a 40 s CPU cap for the first nine groups and 10 s for the rest; each record says which)
  python3 search/run_orbit_families.py "$W/orbit_cover" property_b_certify.py "$W/orbit" 40
  cp "$W/orbit/orbit_families.json" $R/orbit_families.json
  # 3. the Abbott-Hanson family and its symmetric enlargements, as integer programs
  bash search/run_milp.sh "$W" > /dev/null
  # 4. exchange neighbourhood of the 51-edge witness: remove k edges, add k-1 (k = 4 takes about 20 CPU-minutes)
  : > $R/exchange.jsonl
  for k in 2 3 4; do "$W/exchange" 5 $k hypergraphs/aht_5u_51.txt | grep '^{' >> $R/exchange.jsonl; done
  # 5. unstructured local search (control: it does not even find the known 51)
  : > $R/cover_search.jsonl
  for cfg in "4 11 23 200000" "4 11 22 200000" "5 17 51 200000" "5 17 50 200000"; do set -- $cfg
    "$W/cover_search" $1 $2 $3 1 $4 | head -1 | python3 -c "import sys,re,json; l=sys.stdin.read(); print(json.dumps({k:(float(v) if '.' in v else int(v)) for k,v in re.findall(r'(\w+)=([\d.]+)', l)}))" >> $R/cover_search.jsonl
  done
fi
python3 collect_results.py
