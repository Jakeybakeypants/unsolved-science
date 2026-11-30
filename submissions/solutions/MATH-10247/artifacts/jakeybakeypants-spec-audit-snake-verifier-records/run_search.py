#!/usr/bin/env python3
"""Record attempt for MATH-10247: exact local re-optimisation of the published record snakes
and coils (d = 9..13) plus an unseeded beam-search baseline.

    gcc -O2 -o snake_search snake_search.c
    python3 run_search.py --lane A --work /tmp/sib-work          # record snakes: tail + single-window re-routing
    python3 run_search.py --lane B --work /tmp/sib-work          # record coils: windows; endpoint-pivot walks on the snakes
    python3 run_search.py --lane G --work /tmp/sib-work          # unseeded beam-search baseline
    python3 run_search.py --lane D --work /tmp/sib-work          # record snakes: two windows / window + tail
    python3 run_search.py --lane E --work /tmp/sib-work          # record coils: two windows, plateau walk
    python3 run_search.py --lane H --work /tmp/sib-work          # d=12, 13 snakes: deeper search of the windows left open
    python3 run_search.py --lane F --work /tmp/sib-work          # snakes d=10..13: wider windows, longer walks (seed 2)
    python3 run_search.py --lane J --work /tmp/sib-work          # coils d=10..13: escalating windows, longer walks (seed 2)
    python3 run_search.py --lane C --work /tmp/sib-work --census-dir DIR   # Caltech census seeds (not redistributed)
    python3 run_search.py --merge

Every stage is deterministic (node limits and fixed PRNG seeds, no clocks), so the node counts
and outcomes in search_results.json are reproducible; only the wall times depend on the machine.
Each lane is one process.  Every output sequence is re-checked with verify_snake.verify (exact)
and nothing is reported from the C program's own claims.
"""
import argparse
import csv
import json
import pathlib
import re
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_snake as vs  # noqa: E402

BIN = HERE / "snake_search"
LANES = {}

# (seed id, [stages]); stage = ("tail", tmax, limit) | ("window", W, stride, limit) | ("pivot", steps, seed, tailt, limit)
LANE_A = [
    ("sn9",  [("tail", 48, 2_000_000), ("window", 44, 1, 5_000_000), ("window", 52, 2, 5_000_000), ("window", 58, 4, 3_000_000)]),
    ("sn10", [("tail", 48, 2_000_000), ("window", 50, 2, 5_000_000), ("window", 60, 4, 2_000_000)]),
    ("sn11", [("tail", 56, 2_000_000), ("window", 60, 4, 3_000_000), ("window", 72, 8, 3_000_000)]),
    ("sn12", [("tail", 56, 2_000_000), ("window", 64, 4, 2_000_000), ("window", 78, 8, 2_000_000)]),
    ("sn13", [("tail", 56, 2_000_000), ("window", 64, 4, 2_000_000), ("window", 78, 8, 2_000_000)]),
]
LANE_B = [
    ("co9",  [("window", 44, 1, 5_000_000), ("window", 52, 2, 5_000_000)]),
    ("co10", [("window", 50, 2, 5_000_000), ("window", 58, 4, 2_000_000)]),
    ("co11", [("window", 60, 4, 3_000_000), ("window", 70, 8, 2_000_000)]),
    ("co12", [("window", 64, 4, 2_000_000), ("window", 76, 8, 2_000_000)]),
    ("co13", [("window", 64, 4, 2_000_000), ("window", 76, 8, 2_000_000)]),
    ("sn9",  [("pivot", 200_000, 1, 12, 20_000)]),
    ("sn10", [("pivot", 200_000, 1, 12, 20_000)]),
    ("sn11", [("pivot", 100_000, 1, 12, 20_000)]),
    ("sn12", [("pivot", 60_000, 1, 12, 20_000)]),
    ("sn13", [("pivot", 30_000, 1, 12, 20_000)]),
]
# two windows at once, and one window together with a tail (moves a single-window search cannot make),
# then a plateau walk: random equal-length re-routes followed by exact sweeps
# walk stage = ("walk", iters, seed, n_neutral, wmin, wmax, neutral_limit, sweep_W, sweep_stride, sweep_limit, pair_W, pair_stride, pair_limit)
WALK = {9:  ("walk", 20, 1, 40, 24, 48, 50_000, 40, 4, 300_000, 20, 4, 100_000),
        10: ("walk", 100, 1, 60, 20, 40, 50_000, 44, 4, 300_000, 22, 4, 100_000),
        11: ("walk", 100, 1, 80, 16, 32, 20_000, 48, 6, 300_000, 24, 6, 100_000),
        12: ("walk", 50, 1, 150, 16, 32, 20_000, 50, 8, 300_000, 24, 12, 100_000),
        13: ("walk", 30, 1, 300, 16, 32, 20_000, 50, 8, 300_000, 24, 16, 100_000)}
PAIR = {9:  [("pair", 26, 2, 1_000_000, 2), ("pair", 32, 4, 1_000_000, 3)],
        10: [("pair", 28, 4, 1_000_000, 2), ("pair", 34, 6, 500_000, 2)],
        11: [("pair", 30, 4, 1_000_000, 2), ("pair", 38, 8, 500_000, 2)],
        12: [("pair", 30, 6, 1_000_000, 2), ("pair", 38, 12, 500_000, 2)],
        13: [("pair", 30, 8, 1_000_000, 2), ("pair", 38, 16, 500_000, 2)]}
PAIRTAIL = {9: 26, 10: 28, 11: 30, 12: 30, 13: 30}
LANE_D = [(f"sn{d}", PAIR[d] + [("pairtail", 16, PAIRTAIL[d], 2, 1_000_000, 2), ("pairtail", 28, PAIRTAIL[d], 2, 1_000_000, 2), WALK[d]])
          for d in range(9, 14)]
LANE_E = [(f"co{d}", PAIR[d][:1] + [("walk", max(5, WALK[d][1] // 5)) + WALK[d][2:]]) for d in range(9, 14)]
# escalating node limits on the windows a first sweep leaves open (the loosest stretches of the record snakes)
LANE_H = [
    ("sn13", [("deep", 64, 4, 100_000, 2_000_000, 15_000_000)]),
    ("sn12", [("deep", 78, 8, 100_000, 2_000_000, 15_000_000)]),
]
# second round, run after a first report of no gain: wider windows with escalating limits, and longer
# plateau walks with a different seed (coils move far more freely than snakes, so they get the most)
def _walk(d, iters, seed):
    return ("walk", iters, seed) + WALK[d][3:]


LANE_F = [
    ("sn10", [("deep", 72, 4, 100_000, 2_000_000, 20_000_000), _walk(10, 400, 2)]),
    ("sn11", [("deep", 84, 8, 100_000, 2_000_000, 20_000_000), _walk(11, 300, 2)]),
    ("sn12", [("deep", 86, 8, 100_000, 2_000_000, 20_000_000), _walk(12, 200, 2)]),
]
LANE_J = [
    ("co10", [("deep", 58, 4, 100_000, 2_000_000, 20_000_000), _walk(10, 300, 2)]),
    ("co11", [("deep", 60, 4, 100_000, 2_000_000, 20_000_000), _walk(11, 200, 2)]),
]
# Planned but not run (time budget): the same second round for sn13, co12 and co13.
# unseeded baseline: beam search from the empty path, then the same local search
BEAM = [(9, 50_000, 1), (9, 50_000, 2), (10, 30_000, 1), (11, 10_000, 1)]
BEAM_POLISH = [("tail", 40, 500_000), ("window", 36, 2, 500_000), ("pair", 16, 2, 100_000, 2), ("pivot", 50_000, 1, 12, 20_000),
               ("walk", 30, 1, 60, 12, 28, 20_000, 36, 2, 100_000, 16, 4, 50_000)]
CENSUS_POLISH = {9: [("tail", 40, 500_000), ("window", 40, 2, 500_000), ("pair", 20, 4, 100_000, 2), ("pivot", 20_000, 1, 12, 20_000)],
                 10: [("tail", 48, 1_000_000), ("window", 46, 2, 1_000_000), ("pair", 24, 4, 200_000, 2), ("pivot", 50_000, 1, 12, 20_000)]}


def write_seed(path, d, kind, verts):
    path.write_text(f"{d} {kind} {len(verts)}\n" + " ".join(map(str, verts)) + "\n")


def read_seq(path):
    head, body = path.read_text().split("\n", 1)
    d, kind, n = head.split()
    verts = [int(x) for x in body.split()]
    assert len(verts) == int(n)
    return int(d), kind, verts


def run(cmd):
    t0 = time.time()
    p = subprocess.run([str(LANES.get("bin", BIN))] + [str(c) for c in cmd], capture_output=True, text=True)
    return p.returncode, p.stdout.strip().splitlines(), time.time() - t0


def chain(seed_path, stages, work, tag):
    d, kind, verts = read_seq(seed_path)
    rep0 = vs.verify(d, kind, verts)
    assert rep0["valid"], "seed is not valid"
    cur = seed_path
    log = []
    for n, st in enumerate(stages):
        out = work / f"{tag}.s{n}.txt"
        rc, lines, secs = run([st[0], cur, out] + list(st[1:]))
        summary = lines[-1] if lines else ""
        nodes = re.search(r"nodes=(\d+)", summary)
        log.append({"stage": list(st), "returncode": rc, "summary": summary,
                    "improvements": [ln for ln in lines if ln.startswith("IMPROVED")],
                    "detail": [ln for ln in lines if ln.startswith(("deep pass", "open windows"))],
                    "nodes": int(nodes.group(1)) if nodes else None, "wall_seconds": round(secs, 1)})
        if rc != 0:
            break
        cur = out
    d2, kind2, verts2 = read_seq(cur)
    rep = vs.verify(d2, kind2, verts2)
    return {"seed": tag, "d": d, "kind": kind, "seed_length": rep0["length"], "final_valid": rep["valid"],
            "final_length": rep["length"], "gain": (rep["length"] - rep0["length"]) if rep["valid"] else None,
            "stages": log}, (verts2 if rep["valid"] else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lane", choices=["A", "B", "C", "D", "E", "F", "G", "H", "J"])
    ap.add_argument("--bin", help="path of the compiled snake_search (default: next to this script)")
    ap.add_argument("--work", default="work")
    ap.add_argument("--census-dir")
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args()
    table = vs.load_table()
    if a.bin:
        LANES["bin"] = pathlib.Path(a.bin).resolve()
    if a.merge:
        merged = {"problem_id": "MATH-10247", "table_fetched_utc": table["fetched_utc"], "lanes": {}}
        for lane in ("A", "B", "D", "E", "H", "F", "J", "C", "beam"):
            p = HERE / f"search_results_{lane}.json"
            if p.exists():
                merged["lanes"][lane] = json.loads(p.read_text().replace('"nodes_cumulative"', '"nodes"'))
        best = {}
        for lane in merged["lanes"].values():
            for r in lane["runs"]:
                if r["final_valid"]:
                    key = f"d={r['d']} {r['kind']} ({lane['seeding']})"
                    best[key] = max(best.get(key, 0), r["final_length"])
        merged["best_verified_lengths"] = dict(sorted(best.items()))
        merged["new_records"] = [r["seed"] for lane in merged["lanes"].values() for r in lane["runs"]
                                 if lane["seeding"] != "unseeded" and r.get("gain")]
        merged["total_nodes"] = sum(s.get("nodes") or 0 for lane in merged["lanes"].values()
                                    for r in lane["runs"] for s in r["stages"])
        merged["total_stage_wall_seconds"] = round(sum((s.get("wall_seconds") or 0) for lane in merged["lanes"].values()
                                                       for r in lane["runs"] for s in r["stages"])
                                                   + sum(r.get("beam", {}).get("wall_seconds", 0)
                                                         for lane in merged["lanes"].values() for r in lane["runs"]))
        (HERE / "search_results.json").write_text(json.dumps(merged, indent=1) + "\n")
        print(json.dumps(merged["best_verified_lengths"], indent=1))
        print("new records:", merged["new_records"] or "none")
        return 0
    work = pathlib.Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    pub = {s["id"]: s for s in json.loads((HERE / "published_sequences.json").read_text())["sequences"]}
    runs = []
    t0 = time.time()

    def pub_seed(sid):
        s = pub[sid]
        verts = vs.vertices_from_transitions(vs.parse_transitions(s["transitions"], s["alphabet"]))
        kind = "snake" if s["kind"] == "snake" else "coil"
        if kind == "coil":
            verts = verts[:-1]
        p = work / f"seed_{sid}.txt"
        write_seed(p, s["d"], kind, verts)
        return p

    out_json = HERE / f"search_results_{a.lane}.json"

    def flush(seeding, note):
        out_json.write_text(json.dumps({"lane": a.lane, "seeding": seeding, "note": note,
                                        "wall_seconds_total": round(time.time() - t0, 1), "runs": runs}, indent=1) + "\n")

    if a.lane in ("A", "B", "D", "E", "F", "H", "J"):
        note = "seeds: the record sequences listed on minortriad.com/snake (published_sequences.json)"
        for sid, stages in {"A": LANE_A, "B": LANE_B, "D": LANE_D, "E": LANE_E, "F": LANE_F, "H": LANE_H, "J": LANE_J}[a.lane]:
            tag = f"{a.lane}_{sid}_{stages[0][0]}"
            r, _ = chain(pub_seed(sid), stages, work, tag)
            runs.append(r)
            print(tag, r["seed_length"], "->", r["final_length"], flush=True)
            flush("published record", note)
    elif a.lane == "G":
        # unseeded baseline; its own file so the two kinds of result cannot be confused
        out_json = HERE / "search_results_beam.json"
        best_seqs = {}
        for d, width, seed in BEAM:
            raw = work / f"beam_{d}_{width}_{seed}.txt"
            rc, lines, secs = run(["beam", d, width, seed, raw])
            r, verts = chain(raw, BEAM_POLISH, work, f"beam_d{d}_w{width}_s{seed}")
            r["beam"] = {"width": width, "seed": seed, "raw_length": r["seed_length"], "wall_seconds": round(secs, 1)}
            runs.append(r)
            print("beam", d, width, seed, r["seed_length"], "->", r["final_length"], flush=True)
            if verts and (d not in best_seqs or len(verts) > len(best_seqs[d])):
                best_seqs[d] = verts
            flush("unseeded", "beam search from the empty path (coordinates introduced in increasing order), then tail/window/pivot local search")
        ours = {"note": "Snakes found by this submission's unseeded search (all below the published records); vertex lists, bit j = coordinate j.",
                "sequences": [{"d": d, "kind": "snake", "length": len(v) - 1, "vertices": v} for d, v in sorted(best_seqs.items())]}
        (HERE / "our_best_unseeded_snakes.json").write_text(json.dumps(ours) + "\n")
    else:
        if not a.census_dir:
            ap.error("lane C needs --census-dir")
        csv.field_size_limit(10 ** 9)
        note = ("seeds: every d=9 (191) and d=10 (379) record class in record_snakes.csv of "
                "github.com/Math-AI-Caltech/Snake-in-the-Box (verified in place, not redistributed)")
        with open(pathlib.Path(a.census_dir) / "unz" / "record_snakes.csv", newline="") as fh:
            k = 0
            for row in csv.DictReader(fh):
                d = int(row["n"])
                if d not in CENSUS_POLISH:
                    continue
                k += 1
                verts = [int(x) for x in row["vertices"].split()]
                p = work / f"census_{d}_{k}.txt"
                write_seed(p, d, "snake", verts)
                r, _ = chain(p, CENSUS_POLISH[d], work, f"C_census_d{d}_{k}")
                # keep the log small: drop per-stage detail unless something changed
                if not r["gain"]:
                    r["stages"] = [{"stage": s["stage"], "nodes": s["nodes"]} for s in r["stages"]]
                runs.append(r)
                if k % 10 == 0:
                    print("census", k, flush=True)
                    flush("published record", note)
        flush("published record", note)
    print("lane", a.lane, "done in", round(time.time() - t0), "s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
