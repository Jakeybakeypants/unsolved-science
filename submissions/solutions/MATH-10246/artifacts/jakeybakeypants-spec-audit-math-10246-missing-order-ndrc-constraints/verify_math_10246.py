from collections import defaultdict
from itertools import permutations, product


def canonical_graph(n: int, edges: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    if not edges:
        return ()
    edge_set = frozenset((min(u, v), max(u, v)) for u, v in edges)
    best = None
    for perm in permutations(range(n)):
        mapped = tuple(sorted((min(perm[u], perm[v]), max(perm[u], perm[v])) for u, v in edge_set))
        if best is None or mapped < best:
            best = mapped
    return best


def undirected_deck(n: int, edges: tuple[tuple[int, int], ...]) -> tuple:
    cards = []
    for v in range(n):
        remap = {u: i for i, u in enumerate(u for u in range(n) if u != v)}
        sub_edges = tuple((remap[u], remap[w]) for u, w in edges if u != v and w != v)
        cards.append(canonical_graph(n - 1, sub_edges))
    return tuple(sorted(cards))


def canonical_digraph(n: int, arcs: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    if not arcs:
        return ()
    out_deg = [0] * n
    in_deg = [0] * n
    for u, w in arcs:
        out_deg[u] += 1
        in_deg[w] += 1
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for v in range(n):
        buckets[(out_deg[v], in_deg[v])].append(v)
    ordered_blocks = [buckets[k] for k in sorted(buckets)]
    block_perms = [list(permutations(block)) for block in ordered_blocks]
    best = None
    for choice in product(*block_perms):
        new_idx = [0] * n
        idx = 0
        for perm_block in choice:
            for v in perm_block:
                new_idx[v] = idx
                idx += 1
        mapped = tuple(sorted((new_idx[u], new_idx[w]) for u, w in arcs))
        if best is None or mapped < best:
            best = mapped
    return best


def digraph_plain_deck(n: int, arcs: tuple[tuple[int, int], ...]) -> tuple:
    cards = []
    for v in range(n):
        remap = {u: i for i, u in enumerate(u for u in range(n) if u != v)}
        sub_arcs = tuple((remap[u], remap[w]) for u, w in arcs if u != v and w != v)
        cards.append(canonical_digraph(n - 1, sub_arcs))
    return tuple(sorted(cards))


def digraph_ndrc_deck(n: int, arcs: tuple[tuple[int, int], ...]) -> tuple:
    out_deg = [0] * n
    in_deg = [0] * n
    for u, w in arcs:
        out_deg[u] += 1
        in_deg[w] += 1
    cards = []
    for v in range(n):
        remap = {u: i for i, u in enumerate(u for u in range(n) if u != v)}
        sub_arcs = tuple((remap[u], remap[w]) for u, w in arcs if u != v and w != v)
        cards.append((canonical_digraph(n - 1, sub_arcs), out_deg[v], in_deg[v]))
    return tuple(sorted(cards))


def main() -> None:
    print("=== MATH-10246 Specification Audit Reproduction ===")

    # 1. Undirected missing |V(G)| >= 3 constraint: n=2 counterexample
    k2 = ((0, 1),)
    e2 = ()
    k2_iso = canonical_graph(2, k2)
    e2_iso = canonical_graph(2, e2)
    k2_deck = undirected_deck(2, k2)
    e2_deck = undirected_deck(2, e2)
    assert k2_iso != e2_iso and k2_deck == e2_deck
    print("[1] Undirected n=2 counterexample (missing |V(G)| >= 3 constraint):")
    print(f"    K2 canonical={k2_iso}, deck={k2_deck}")
    print(f"    E2 canonical={e2_iso}, deck={e2_deck}")
    print("    -> Non-isomorphic graphs with IDENTICAL vertex-deleted decks.")

    # 2. Exhaustive digraph check for n = 2, 3, 4 (plain deck vs NDRC degree-associated deck)
    print("\n[2] Exhaustive digraph check (plain vertex-deleted deck vs NDRC degree-associated deck):")
    sample_n4_pair = None
    for n in (2, 3, 4):
        all_pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
        iso_classes: dict[tuple, tuple] = {}
        for mask in range(1 << len(all_pairs)):
            arcs = tuple(all_pairs[i] for i in range(len(all_pairs)) if (mask >> i) & 1)
            canon = canonical_digraph(n, arcs)
            if canon not in iso_classes:
                iso_classes[canon] = arcs

        plain_buckets: dict[tuple, list[tuple]] = defaultdict(list)
        ndrc_buckets: dict[tuple, list[tuple]] = defaultdict(list)
        for canon, arcs in iso_classes.items():
            plain_buckets[digraph_plain_deck(n, arcs)].append(canon)
            ndrc_buckets[digraph_ndrc_deck(n, arcs)].append(canon)

        plain_collisions = [b for b in plain_buckets.values() if len(b) > 1]
        ndrc_collisions = [b for b in ndrc_buckets.values() if len(b) > 1]
        if n == 4 and plain_collisions and sample_n4_pair is None:
            b = plain_collisions[0]
            sample_n4_pair = (iso_classes[b[0]], iso_classes[b[1]])
        print(
            f"    n={n}: iso_classes={len(iso_classes)}, "
            f"plain_deck_collision_buckets={len(plain_collisions)} "
            f"(digraphs_involved={sum(len(b) for b in plain_collisions)}), "
            f"ndrc_deck_collision_buckets={len(ndrc_collisions)}"
        )

    assert sample_n4_pair is not None
    d1, d2 = sample_n4_pair
    assert canonical_digraph(4, d1) != canonical_digraph(4, d2)
    assert digraph_plain_deck(4, d1) == digraph_plain_deck(4, d2)
    assert digraph_ndrc_deck(4, d1) != digraph_ndrc_deck(4, d2)
    print("\n[3] Concrete n=4 digraph counterexample to plain vertex-deleted reconstruction:")
    print(f"    D1 arcs = {d1}")
    print(f"    D2 arcs = {d2}")
    print(f"    Isomorphic? {canonical_digraph(4, d1) == canonical_digraph(4, d2)}")
    print(f"    Plain vertex-deleted decks identical? {digraph_plain_deck(4, d1) == digraph_plain_deck(4, d2)}")
    print(f"    NDRC degree-associated decks identical? {digraph_ndrc_deck(4, d1) == digraph_ndrc_deck(4, d2)}")


if __name__ == "__main__":
    main()
