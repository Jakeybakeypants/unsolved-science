import math
import re
from fractions import Fraction
from itertools import combinations

TITLE = "Chvátal's toughness conjecture, that there is a number such that every -tough graph is..."
STATEMENT = "Chvátal's toughness conjecture, that there is a number such that every -tough graph is Hamiltonian{{citation"
ADAPTER = "exact_numeric_verifier"
SUBFIELD = "Optimization & Operations Research"

def connected_components(n, adj, removed):
    visited = set(removed)
    comps = 0
    for start in range(n):
        if start in visited:
            continue
        comps += 1
        stack = [start]
        visited.add(start)
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in visited:
                    visited.add(v)
                    stack.append(v)
    return comps

def exact_toughness(n, adj):
    best = None
    witness = None
    for r in range(n + 1):
        for subset in combinations(range(n), r):
            s = set(subset)
            c = connected_components(n, adj, s)
            if c >= 2:
                ratio = Fraction(len(s), c)
                if best is None or ratio < best:
                    best = ratio
                    witness = (sorted(s), c)
    return (math.inf, None) if best is None else (best, witness)

def is_hamiltonian(n, adj):
    if n < 3:
        return False
    full = (1 << n) - 1
    dp = [0] * (1 << n)
    dp[1] = 1
    for mask in range(1, 1 << n):
        if not (mask & 1):
            continue
        ends = dp[mask]
        if ends == 0:
            continue
        for u in range(n):
            if (ends >> u) & 1:
                for v in adj[u]:
                    if not ((mask >> v) & 1):
                        dp[mask | (1 << v)] |= (1 << v)
    final_ends = dp[full]
    for u in range(1, n):
        if ((final_ends >> u) & 1) and (0 in adj[u]):
            return True
    return False

def complete_graph(n):
    return [{j for j in range(n) if j != i} for i in range(n)]

def petersen_graph():
    verts = list(combinations(range(5), 2))
    n = len(verts)
    adj = [set() for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if set(verts[i]).isdisjoint(verts[j]):
                adj[i].add(j)
                adj[j].add(i)
    return n, adj

def main():
    missing_var = bool(re.search(r"every\s+-tough", STATEMENT))
    unclosed_template = ("{{" in STATEMENT) and ("}}" not in STATEMENT)
    truncated_title = TITLE.endswith("...")
    print("=== MATH-10237 Spec Audit ===")
    print(f"Missing toughness parameter before '-tough': {missing_var}")
    print(f"Unclosed MediaWiki template '{{{{citation': {unclosed_template}")
    print(f"Truncated title: {truncated_title}")
    print(f"Adapter / Subfield: {ADAPTER} / {SUBFIELD}")

    print("--- Boundary Counterexamples (omitted |V(G)| >= 3) ---")
    vacuous_failures = 0
    for n in (1, 2, 3):
        adj = complete_graph(n)
        tau, _ = exact_toughness(n, adj)
        ham = is_hamiltonian(n, adj)
        if tau == math.inf and not ham:
            vacuous_failures += 1
        print(f"K_{n}: |V|={n}, cutset_toughness={tau}, hamiltonian={ham}")
    print(f"Trivial counterexamples with |V|<3 satisfying tau=+inf >= t for ALL finite t: {vacuous_failures}/2")

    n_p, adj_p = petersen_graph()
    tau_p, witness_p = exact_toughness(n_p, adj_p)
    ham_p = is_hamiltonian(n_p, adj_p)
    print("--- Exact Finite Check on Petersen Graph KG(5,2) ---")
    print(f"|V|={n_p}, |E|={sum(len(a) for a in adj_p)//2}, subsets_checked={1 << n_p}")
    print(f"exact_toughness={tau_p} (~{float(tau_p):.4f}), witness_S={witness_p[0]}, components={witness_p[1]}, hamiltonian={ham_p}")
    print("Conclusion: Finite exact_numeric_verifier checks can refute candidate thresholds (e.g. t <= 4/3) but cannot prove or refute (exists t, forall G).")

if __name__ == "__main__":
    main()
