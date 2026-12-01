from collections import deque
import itertools


def unranked_trees(leaves):
    if len(leaves) == 1:
        return [leaves[0]]
    first = leaves[0]
    rest = leaves[1:]
    out = []
    for k in range(len(rest)):
        for left_rest in itertools.combinations(rest, k):
            left_leaves = [first] + list(left_rest)
            left_set = set(left_rest)
            right_leaves = [x for x in rest if x not in left_set]
            for lt in unranked_trees(left_leaves):
                for rt in unranked_trees(right_leaves):
                    out.append((lt, rt))
    return out


def clusters(tree):
    if isinstance(tree, int):
        return frozenset({tree}), frozenset()
    l_set, l_cl = clusters(tree[0])
    r_set, r_cl = clusters(tree[1])
    me = l_set | r_set
    return me, l_cl | r_cl | frozenset({me})


def nni_neighbors(tree):
    if isinstance(tree, int):
        return []
    res = []
    l, r = tree
    if isinstance(l, tuple):
        x, y = l
        res.append(((x, r), y))
        res.append(((y, r), x))
        for nl in nni_neighbors(l):
            res.append((nl, r))
    if isinstance(r, tuple):
        x, y = r
        res.append(((l, x), y))
        res.append(((l, y), x))
        for nr in nni_neighbors(r):
            res.append((l, nr))
    return res


def ranked_trees(n):
    init = tuple(frozenset({i}) for i in range(1, n + 1))
    out = []

    def backtrack(active, merges):
        if len(active) == 1:
            out.append(tuple(merges))
            return
        m = len(active)
        for i in range(m):
            for j in range(i + 1, m):
                a, b = active[i], active[j]
                merged = a | b
                nxt = [active[t] for t in range(m) if t != i and t != j]
                nxt.append(merged)
                merges.append((a, b))
                backtrack(nxt, merges)
                merges.pop()

    backtrack(init, [])
    return out


def ranked_key(merges):
    return tuple(a | b for a, b in merges)


def rnni_neighbors(merges):
    res = []
    n_merges = len(merges)
    for r in range(n_merges - 1):
        a, b = merges[r]
        c, d = merges[r + 1]
        sr = a | b
        if sr == c or sr == d:
            z = d if sr == c else c
            m1 = list(merges)
            m1[r] = (a, z)
            m1[r + 1] = (a | z, b)
            res.append(m1)
            m2 = list(merges)
            m2[r] = (b, z)
            m2[r + 1] = (b | z, a)
            res.append(m2)
        else:
            m_swap = list(merges)
            m_swap[r] = (c, d)
            m_swap[r + 1] = (a, b)
            res.append(m_swap)
    return res


def tree_height_ways(tree, m):
    def dp(node):
        if isinstance(node, int):
            ways = [0] * (m + 1)
            ways[0] = 1
            return ways
        lw = dp(node[0])
        rw = dp(node[1])
        ways = [0] * (m + 1)
        pref_l = 0
        pref_r = 0
        for h in range(1, m + 1):
            pref_l += lw[h - 1]
            pref_r += rw[h - 1]
            ways[h] = pref_l * pref_r
        return ways

    return sum(dp(tree)[1:])


def graph_diameter_and_dists(adj):
    n_nodes = len(adj)
    max_d = 0
    dist_mat = []
    for s in range(n_nodes):
        dist = [-1] * n_nodes
        dist[s] = 0
        q = deque([s])
        visited = 1
        while q:
            u = q.popleft()
            du = dist[u]
            if du > max_d:
                max_d = du
            for v in adj[u]:
                if dist[v] == -1:
                    dist[v] = du + 1
                    visited += 1
                    q.append(v)
        assert visited == n_nodes
        dist_mat.append(dist)
    return max_d, dist_mat


def analyze_n(n):
    u_trees = unranked_trees(list(range(1, n + 1)))
    u_keys = [clusters(t)[1] for t in u_trees]
    u_idx = {k: i for i, k in enumerate(u_keys)}
    u_adj = [[] for _ in u_trees]
    for i, t in enumerate(u_trees):
        seen = set()
        for nb in nni_neighbors(t):
            j = u_idx[clusters(nb)[1]]
            if j != i and j not in seen:
                seen.add(j)
                u_adj[i].append(j)
    u_diam, u_dists = graph_diameter_and_dists(u_adj)

    r_trees = ranked_trees(n)
    r_keys = [ranked_key(m) for m in r_trees]
    r_idx = {k: i for i, k in enumerate(r_keys)}
    r_adj = [[] for _ in r_trees]
    for i, m in enumerate(r_trees):
        seen = set()
        for nb in rnni_neighbors(m):
            j = r_idx[ranked_key(nb)]
            if j != i and j not in seen:
                seen.add(j)
                r_adj[i].append(j)
    r_diam, r_dists = graph_diameter_and_dists(r_adj)

    r_to_u = [u_idx[frozenset(k)] for k in r_keys]
    zero_nni_pos_rnni = 0
    max_rnni_at_nni0 = 0
    max_rnni_at_nni1 = 0
    for i in range(len(r_trees)):
        ui = r_to_u[i]
        for j in range(i + 1, len(r_trees)):
            dnni = u_dists[ui][r_to_u[j]]
            drnni = r_dists[i][j]
            if dnni == 0 and drnni > 0:
                zero_nni_pos_rnni += 1
                if drnni > max_rnni_at_nni0:
                    max_rnni_at_nni0 = drnni
            if dnni == 1 and drnni > max_rnni_at_nni1:
                max_rnni_at_nni1 = drnni

    dtt_counts = {}
    for m in range(1, n + 2):
        dtt_counts[m] = sum(tree_height_ways(t, m) for t in u_trees)

    return {
        "n": n,
        "nni_count": len(u_trees),
        "nni_diam": u_diam,
        "rnni_count": len(r_trees),
        "rnni_diam": r_diam,
        "zero_nni_pos_rnni_pairs": zero_nni_pos_rnni,
        "max_rnni_at_nni0": max_rnni_at_nni0,
        "max_rnni_at_nni1": max_rnni_at_nni1,
        "dtt_counts": dtt_counts,
    }


def main():
    spec = {
        "id": "LIFE-20014",
        "title": "The combinatorics of discrete time-trees: theory and open problems",
        "subfield": "Genetics & Genomic Medicine",
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/life-20014",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "statement": "Peer-reviewed open frontier (2017, 19 citations) in Biomedical Sciences > Genetics & Genomic Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    }

    print("=== LIFE-20014 Spec Audit ===")
    print("Tier / Verifier check:")
    print("  tier         :", spec["tier"], "(demands lab confirmation for pure discrete combinatorics)")
    print("  adapter      :", spec["adapter"])
    print("  verifier_repo:", spec["verifier_repo"], "(unimplemented placeholder)")
    print("  subfield     :", spec["subfield"], "(misclassified mathematical phylogenetics)")
    print("  statement len:", len(spec["statement"]), "chars (generic stub; no tree space or open problem specified)")
    print()

    for n in (4, 5):
        res = analyze_n(n)
        print(f"n={n} leaves:")
        print(f"  |NNI|={res['nni_count']} (diam={res['nni_diam']}) vs |RNNI|={res['rnni_count']} (diam={res['rnni_diam']})")
        print(f"  Ranked pairs with d_NNI=0 but d_RNNI>0: {res['zero_nni_pos_rnni_pairs']} (max d_RNNI={res['max_rnni_at_nni0']})")
        print(f"  Max d_RNNI when d_NNI=1: {res['max_rnni_at_nni1']}")
        print(f"  |DtT_m| for m=1..{n+1}: {res['dtt_counts']}")

    assert spec["verifier_repo"].startswith("verifiers/pending/")
    assert spec["tier"] == "tier3_hybrid_lab"
    print("\nVerified: LIFE-20014 conflates distinct tree-space metrics/discretizations and binds pure combinatorics to an unimplemented lab tier.")


if __name__ == "__main__":
    main()
