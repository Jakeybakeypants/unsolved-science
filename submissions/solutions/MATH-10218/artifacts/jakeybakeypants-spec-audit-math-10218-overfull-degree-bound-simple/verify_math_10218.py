from __future__ import annotations


def is_k_edge_colorable(n: int, edges: list[tuple[int, int]], k: int) -> bool:
    m = len(edges)
    used = [0] * n
    all_mask = (1 << k) - 1
    deg = [0] * n
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    if max(deg, default=0) > k:
        return False

    colored = [False] * m
    fixed_count = 0
    for v in range(n):
        if deg[v] == k:
            c = 0
            for idx, (eu, ev) in enumerate(edges):
                if eu == v or ev == v:
                    other = ev if eu == v else eu
                    if (used[v] | used[other]) & (1 << c):
                        return False
                    used[v] |= 1 << c
                    used[other] |= 1 << c
                    colored[idx] = True
                    fixed_count += 1
                    c += 1
            break

    def backtrack(rem: int) -> bool:
        if rem == 0:
            return True
        best_idx = -1
        best_avail = 0
        best_cnt = k + 1
        for idx in range(m):
            if not colored[idx]:
                u, v = edges[idx]
                avail = all_mask & ~(used[u] | used[v])
                if avail == 0:
                    return False
                cnt = avail.bit_count()
                if cnt < best_cnt:
                    best_cnt = cnt
                    best_idx = idx
                    best_avail = avail
                    if cnt == 1:
                        break
        u, v = edges[best_idx]
        colored[best_idx] = True
        avail = best_avail
        while avail:
            lsb = avail & -avail
            avail ^= lsb
            used[u] |= lsb
            used[v] |= lsb
            if backtrack(rem - 1):
                return True
            used[u] ^= lsb
            used[v] ^= lsb
        colored[best_idx] = False
        return False

    return backtrack(m - fixed_count)


def find_overfull_subgraphs(
    n: int, edges: list[tuple[int, int]], delta_g: int
) -> tuple[list[tuple[int, int, int]], int]:
    overfull = []
    max_excess = -(10**9)
    for mask in range(1, 1 << n):
        k = mask.bit_count()
        sub_deg = [0] * n
        edge_count = 0
        for u, v in edges:
            if ((mask >> u) & 1) and ((mask >> v) & 1):
                edge_count += 1
                sub_deg[u] += 1
                sub_deg[v] += 1
        max_sub_deg = max(sub_deg)
        bound = delta_g * (k // 2)
        excess = edge_count - bound
        if excess > max_excess:
            max_excess = excess
        if max_sub_deg == delta_g and edge_count > bound:
            overfull.append((mask, edge_count, bound))
    return overfull, max_excess


def main() -> None:
    petersen_edges = [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
        (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
        (5, 7), (7, 9), (9, 6), (6, 8), (8, 5),
    ]

    # Counterexample 1: Simple graph G1 = Petersen - v9 (n=9, Delta=3 = n/3)
    n1 = 9
    g1_edges = [(u, v) for u, v in petersen_edges if u != 9 and v != 9]
    deg1 = [0] * n1
    for u, v in g1_edges:
        deg1[u] += 1
        deg1[v] += 1
    delta1 = max(deg1)
    assert len(set(g1_edges)) == len(g1_edges)
    assert delta1 == 3 and delta1 * 3 >= n1

    col1_3 = is_k_edge_colorable(n1, g1_edges, 3)
    col1_4 = is_k_edge_colorable(n1, g1_edges, 4)
    over1, max_ex1 = find_overfull_subgraphs(n1, g1_edges, delta1)

    print("=== Counterexample 1 (Non-strict inequality Delta >= n/3) ===")
    print(f"G1 = Petersen - v9: n={n1}, |E|={len(g1_edges)}, Delta={delta1}, n/3={n1 / 3:.4f}")
    print(f"3-edge-colorable: {col1_3}, 4-edge-colorable: {col1_4} => chi'(G1)=4 (Class 2)")
    print(f"Overfull subgraphs S with Delta(S)=={delta1}: {len(over1)}, max(|E(G1[U])| - Delta*floor(|U|/2))={max_ex1}")

    assert not col1_3 and col1_4
    assert len(over1) == 0 and max_ex1 == 0

    # Counterexample 2: Multigraph G2 = Petersen + spoke matching (n=10, Delta=4 > n/3)
    n2 = 10
    spokes = [(0, 5), (1, 6), (2, 7), (3, 8), (4, 9)]
    g2_edges = petersen_edges + spokes
    deg2 = [0] * n2
    for u, v in g2_edges:
        deg2[u] += 1
        deg2[v] += 1
    delta2 = max(deg2)
    assert delta2 == 4 and delta2 * 3 > n2

    col2_4 = is_k_edge_colorable(n2, g2_edges, 4)
    col2_5 = is_k_edge_colorable(n2, g2_edges, 5)
    over2, max_ex2 = find_overfull_subgraphs(n2, g2_edges, delta2)

    print("\n=== Counterexample 2 (Missing simple-graph hypothesis, Delta > n/3) ===")
    print(f"G2 = Petersen + spoke matching: n={n2}, |E|={len(g2_edges)}, Delta={delta2}, n/3={n2 / 3:.4f}")
    print(f"4-edge-colorable: {col2_4}, 5-edge-colorable: {col2_5} => chi'(G2)=5 (Class 2)")
    print(f"Overfull subgraphs S with Delta(S)=={delta2}: {len(over2)}, max(|E(G2[U])| - Delta*floor(|U|/2))={max_ex2}")

    assert not col2_4 and col2_5
    assert len(over2) == 0 and max_ex2 == 0
    print("\nVerified: Both counterexamples refute the verbatim MATH-10218 statement.")


if __name__ == "__main__":
    main()
