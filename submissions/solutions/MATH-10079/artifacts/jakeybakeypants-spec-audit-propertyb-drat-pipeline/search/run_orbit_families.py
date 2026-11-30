#!/usr/bin/env python3
"""Runs orbit_cover (budget 50 edges) over a list of permutation groups and writes
orbit_families.json.  Each group is given by generators; a generator is a list of cycles
on the points 0..N-1 (points not mentioned are fixed).

Usage: run_orbit_families.py <orbit_cover binary> <property_b_certify.py> <workdir> [cpu_seconds_per_group=40] [first_index=0]
(with first_index > 0 the earlier entries of an existing <workdir>/orbit_families.json are kept)
Any witness is passed to property_b_certify.py; only a CERTIFIED verdict counts.
"""
import json, os, subprocess, sys

def blocks(sizes):
    out, s = [], 0
    for z in sizes:
        out.append(list(range(s, s + z))); s += z
    return out, s

def product_of_rotations(sizes, groups):
    """sizes: block sizes; groups: for each generator, the blocks it rotates together."""
    bl, n = blocks(sizes)
    return n, [[bl[i] for i in g] for g in groups]

def regular_abelian(orders):
    """Z_a x Z_b x ... acting on itself; point = mixed-radix index."""
    import itertools
    pts = list(itertools.product(*[range(o) for o in orders]))
    idx = {p: i for i, p in enumerate(pts)}
    gens = []
    for k, o in enumerate(orders):
        seen, cyc = set(), []
        for p in pts:
            if p in seen: continue
            c, q = [], p
            while q not in seen:
                seen.add(q); c.append(idx[q]); q = q[:k] + ((q[k] + 1) % o,) + q[k+1:]
            cyc.append(c)
        gens.append(cyc)
    return len(pts), gens

FAMILIES = []
def add(name, ng, budget=50): FAMILIES.append((name, ng[0], ng[1], budget))

# calibration: the symmetry of the 51-edge Abbott-Hanson hypergraph, with budget 51 (must find it) and 50
add("Z7xZ5 on 7+5+5 (Abbott-Hanson symmetry), budget 51", product_of_rotations([7,5,5], [[0],[1,2]]), 51)
add("Z7xZ5 on 7+5+5 (Abbott-Hanson symmetry)", product_of_rotations([7,5,5], [[0],[1,2]]))
add("Z7xZ5 on 7+5+5+5", product_of_rotations([7,5,5,5], [[0],[1,2,3]]))
add("Z7xZ5 on 7+7+5", product_of_rotations([7,7,5], [[0,1],[2]]))
add("Z7xZ5 on 7+7+5+5", product_of_rotations([7,7,5,5], [[0,1],[2,3]]))
add("Z7xZ3 on 7+3+3+3", product_of_rotations([7,3,3,3], [[0],[1,2,3]]))
add("Z7xZ3 on 7+7+3", product_of_rotations([7,7,3], [[0,1],[2]]))
add("Z7xZ3 on 7+7+3+3", product_of_rotations([7,7,3,3], [[0,1],[2,3]]))
add("Z5xZ3 on 5+5+3+3", product_of_rotations([5,5,3,3], [[0,1],[2,3]]))
add("Z5xZ3 on 5+5+5+3", product_of_rotations([5,5,5,3], [[0,1,2],[3]]))
add("Z5xZ3 on 5+5+3+3+3", product_of_rotations([5,5,3,3,3], [[0,1],[2,3,4]]))
add("Z5xZ5 on (5+5)+(5+5)", product_of_rotations([5,5,5,5], [[0,1],[2,3]]))
add("Z5xZ5 on (5+5)+5", product_of_rotations([5,5,5], [[0,1],[2]]))
add("Z7xZ7 on 7+7", product_of_rotations([7,7], [[0],[1]]))
add("Z7xZ7 on 7+(7+7)", product_of_rotations([7,7,7], [[0],[1,2]]))
add("Z7xZ4 on 7+4+4", product_of_rotations([7,4,4], [[0],[1,2]]))
add("Z7xZ4 on 7+4+4+4", product_of_rotations([7,4,4,4], [[0],[1,2,3]]))
add("Z7xZ6 on 7+6+6", product_of_rotations([7,6,6], [[0],[1,2]]))
add("Z7xZ6 on 7+6", product_of_rotations([7,6], [[0],[1]]))
add("Z3xZ5 on 3+(5+5+5)", product_of_rotations([3,5,5,5], [[0],[1,2,3]]))
add("Z3xZ7 on 3+7+7", product_of_rotations([3,7,7], [[0],[1,2]]))
for orders in ([4,4],[2,8],[2,2,4],[2,2,2,2],[3,6],[2,3,3],[2,10],[2,2,5],[3,3,2],[2,9],[4,5],[2,7],[2,11],[3,7],[4,6],[2,12],[2,2,6]):
    n, g = regular_abelian(orders)
    add("regular action of " + "x".join(f"Z{o}" for o in orders) + f" on {n} points", (n, g))
for v in range(12, 23):
    for f in (1, 2, 3):
        if v + f <= 21 and f <= 2:
            add(f"Z{v} on {v} points plus {f} fixed", (v + f, [[list(range(v))]]))
# the plain cyclic groups again, as an independent cross-check of cyclic_exhaust.c
for v in range(11, 26):
    add(f"Z{v} on {v} points (cross-check of cyclic_exhaust)", (v, [[list(range(v))]]))
# larger families that still contain the Abbott-Hanson hypergraph (may hit the limit)
add("Z5 on 5+5 plus 7 fixed (contains Abbott-Hanson)", (17, [[list(range(7,12)), list(range(12,17))]]))
add("Z7 on 7 plus 10 fixed (contains Abbott-Hanson)", (17, [[list(range(7))]]))

def main():
    binary, certify, work = sys.argv[1], sys.argv[2], sys.argv[3]
    cpu = sys.argv[4] if len(sys.argv) > 4 else "40"
    first = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    os.makedirs(work, exist_ok=True)
    prev = os.path.join(work, "orbit_families.json")
    out = json.load(open(prev))[:first] if first and os.path.exists(prev) else []
    for i, (name, n, gens, budget) in enumerate(FAMILIES):
        if i < first: continue
        perms = []
        for cycles in gens:
            p = list(range(n))
            for c in cycles:
                for j, x in enumerate(c): p[x] = c[(j + 1) % len(c)]
            perms.append(p)
        text = f"{n} {len(perms)}\n" + "\n".join(" ".join(map(str, p)) for p in perms) + "\n"
        r = subprocess.run([binary, str(budget), "2000000000", cpu], input=text, capture_output=True, text=True)
        lines = r.stdout.splitlines()
        if not lines:
            out.append({"family": name, "error": r.stderr[-200:] or f"exit {r.returncode}"}); continue
        rec = {"family": name, "cpu_limit_s": float(cpu), **json.loads(lines[0])}
        if rec["witnesses"] > 0:
            ef = os.path.join(work, f"witness_{i}.txt")
            open(ef, "w").write("\n".join(lines[1:]) + "\n")
            c = subprocess.run([sys.executable, certify, ef, "--n", "5", "--out", os.path.join(work, f"witness_{i}")],
                               capture_output=True, text=True)
            rec["certify_verdict"] = c.stdout.strip()
        out.append(rec); print(json.dumps(rec), flush=True)
        json.dump(out, open(os.path.join(work, "orbit_families.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
