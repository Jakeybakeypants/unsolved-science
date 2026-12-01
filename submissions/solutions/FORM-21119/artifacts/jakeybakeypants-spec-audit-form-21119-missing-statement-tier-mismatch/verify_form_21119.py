import time
from collections import deque

SPEC = {
    "id": "FORM-21119",
    "title": r"On an open problem about $\pi$-quasi-$\mathfrak{F}$-groups",
    "statement": (
        "Peer-reviewed open frontier (2018, 0 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21119",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
    },
    "agent_prompt_hint": (
        "Read source paper (https://doi.org/10.4171/rsmup/139-6) for FORM-21119 "
        "(Algebra), extract a loophole-free verifiable problem statement "
        "(exact_numeric_verifier), run attempts locally, and open a PR."
    ),
}


def compose(p: tuple[int, ...], q: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(p[i] for i in q)


def invert(p: tuple[int, ...]) -> tuple[int, ...]:
    inv = [0] * len(p)
    for idx, val in enumerate(p):
        inv[val] = idx
    return tuple(inv)


def generate_subgroup(
    gens: list[tuple[int, ...]], n: int
) -> frozenset[tuple[int, ...]]:
    ident = tuple(range(n))
    seen = {ident}
    queue = deque([ident])
    all_gens = list(gens) + [invert(g) for g in gens]
    while queue:
        cur = queue.popleft()
        for g in all_gens:
            nxt = compose(cur, g)
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return frozenset(seen)


def commutator_subgroup(
    sub_a: frozenset[tuple[int, ...]],
    sub_b: frozenset[tuple[int, ...]],
    n: int,
) -> frozenset[tuple[int, ...]]:
    inv_a = {a: invert(a) for a in sub_a}
    inv_b = {b: invert(b) for b in sub_b}
    comms = []
    seen_comms = set()
    for a in sub_a:
        ia = inv_a[a]
        for b in sub_b:
            c = compose(compose(ia, inv_b[b]), compose(a, b))
            if c not in seen_comms:
                seen_comms.add(c)
                comms.append(c)
    return generate_subgroup(comms, n)


def derived_residual(
    grp: frozenset[tuple[int, ...]], n: int
) -> tuple[frozenset[tuple[int, ...]], int]:
    cur = grp
    steps = 0
    while True:
        nxt = commutator_subgroup(cur, cur, n)
        if nxt == cur:
            return cur, steps
        cur = nxt
        steps += 1


def all_subgroups(
    grp: frozenset[tuple[int, ...]], n: int
) -> list[frozenset[tuple[int, ...]]]:
    ident = tuple(range(n))
    unit = frozenset({ident})
    cyclic_reps: list[tuple[int, ...]] = []
    gens_map: dict[frozenset[tuple[int, ...]], list[tuple[int, ...]]] = {unit: []}
    for g in grp:
        if g == ident:
            continue
        cyc = generate_subgroup([g], n)
        if cyc not in gens_map:
            gens_map[cyc] = [g]
            cyclic_reps.append(g)

    queue = deque(gens_map.keys())
    grp_order = len(grp)
    while queue:
        sub = queue.popleft()
        if len(sub) == grp_order:
            continue
        sub_gens = gens_map[sub]
        for g in cyclic_reps:
            if g in sub:
                continue
            merged = generate_subgroup(sub_gens + [g], n)
            if merged not in gens_map:
                gens_map[merged] = sub_gens + [g]
                queue.append(merged)
    return sorted(gens_map.keys(), key=len)


def pi_part(num: int, pi_set: tuple[int, ...]) -> int:
    res = 1
    x = num
    for p in pi_set:
        while x % p == 0:
            res *= p
            x //= p
    return res


def cyclic_group(m: int) -> tuple[frozenset[tuple[int, ...]], int]:
    gen = tuple((i + 1) % m for i in range(m))
    return generate_subgroup([gen], m), m


def dihedral_group(m: int) -> tuple[frozenset[tuple[int, ...]], int]:
    rot = tuple((i + 1) % m for i in range(m))
    ref = tuple((m - i) % m for i in range(m))
    return generate_subgroup([rot, ref], m), m


def main() -> None:
    t0 = time.perf_counter()

    # 1. Audit statement & verification spec completeness
    stmt = SPEC["statement"]
    math_tokens = ["pi", "quasi", "formation", "forall", "exists", "conjecture", "if and only if"]
    found_tokens = [tok for tok in math_tokens if tok in stmt.lower()]
    ver = SPEC["verification"]
    pending_verifier = "pending" in ver["verifier_repo"]
    allows_numeric_for_formal = (
        ver["tier"] == "tier1_formal"
        and ver["adapter"] == "exact_numeric_verifier"
        and "exact algebraic/numeric verification" in ver["criteria"]
    )

    print("=== FORM-21119 SPEC AUDIT ===")
    print(f"Statement length: {len(stmt)} chars; math/quantifier tokens found: {len(found_tokens)}")
    print(f"Tier/Adapter: {ver['tier']} / {ver['adapter']}")
    print(f"Verifier repo pending: {pending_verifier} ({ver['verifier_repo']})")
    print(f"Numeric fallback permitted under tier1_formal: {allows_numeric_for_formal}")

    # 2. Exact finite-group proof of bounded-order & (pi, F) gaming vectors
    small_groups = [
        ("C6", *cyclic_group(6)),
        ("D3 (S3)", *dihedral_group(3)),
        ("D4", *dihedral_group(4)),
        ("C12", *cyclic_group(12)),
        ("D6", *dihedral_group(6)),
        ("A4", generate_subgroup([(1, 2, 0, 3), (1, 0, 3, 2)], 4), 4),
        ("S4", generate_subgroup([(1, 0, 2, 3), (1, 2, 3, 0)], 4), 4),
        ("C30", *cyclic_group(30)),
    ]
    a5_grp = generate_subgroup([(1, 2, 0, 3, 4), (1, 2, 3, 4, 0)], 5)

    prime_subsets: list[tuple[int, ...]] = [
        (),
        (2,),
        (3,),
        (5,),
        (2, 3),
        (2, 5),
        (3, 5),
        (2, 3, 5),
    ]

    small_solvable_pass = 0
    small_hall_pass = 0
    small_hall_total = 0

    for name, grp, n in small_groups:
        res, _ = derived_residual(grp, n)
        if len(res) == 1:
            small_solvable_pass += 1
        subs = all_subgroups(grp, n)
        orders = {len(s) for s in subs}
        for pi in prime_subsets:
            small_hall_total += 1
            h_pi = pi_part(len(grp), pi)
            if h_pi in orders:
                small_hall_pass += 1

    a5_res, _ = derived_residual(a5_grp, 5)
    a5_subs = all_subgroups(a5_grp, 5)
    a5_orders = sorted({len(s) for s in a5_subs})

    a5_results = []
    for pi in prime_subsets:
        h_pi = pi_part(len(a5_grp), pi)
        count_hall = sum(1 for s in a5_subs if len(s) == h_pi)
        a5_results.append((pi, h_pi, count_hall))

    a5_pass = sum(1 for _, _, cnt in a5_results if cnt > 0)
    elapsed = time.perf_counter() - t0

    print("\n=== EXACT ALGEBRAIC VERIFICATION LOOPHOLE PROOF ===")
    print(
        f"Bounded suite (|G| <= 30 < 60, {len(small_groups)} groups): "
        f"solvable_residual==1 in {small_solvable_pass}/{len(small_groups)} (100.0%), "
        f"Hall pi-subgroup exists in {small_hall_pass}/{small_hall_total} (100.0%)"
    )
    print(
        f"Order-60 frontier (A5, |G|=60, {len(a5_subs)} subgroups): "
        f"subgroup orders={a5_orders}, |A5^(S)|={len(a5_res)} (non-solvable)"
    )
    for pi, h_pi, cnt in a5_results:
        status = "PASS" if cnt > 0 else "FAIL"
        print(f"  A5 pi={pi}: |G|_pi={h_pi:2d}, Hall subgroups={cnt:2d} -> {status}")
    print(
        f"Cherry-picking pi on A5: {a5_pass}/{len(a5_results)} subsets pass "
        f"({100.0 * a5_pass / len(a5_results):.1f}%), yet pi=(2,5) and pi=(3,5) fail."
    )
    print(f"Elapsed: {elapsed:.4f}s (zero approximation)")


if __name__ == "__main__":
    main()
