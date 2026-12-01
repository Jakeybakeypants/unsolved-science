import math
from collections import deque


def compose(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(a[x] for x in b)


def invert(p: tuple[int, ...]) -> tuple[int, ...]:
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[v] = i
    return tuple(inv)


def cycle_count(p: tuple[int, ...]) -> int:
    n = len(p)
    seen = [False] * n
    cycles = 0
    for i in range(n):
        if not seen[i]:
            cycles += 1
            cur = i
            while not seen[cur]:
                seen[cur] = True
                cur = p[cur]
    return cycles


def index_of(p: tuple[int, ...]) -> int:
    return len(p) - cycle_count(p)


def is_transitive(gens: list[tuple[int, ...]], n: int) -> bool:
    seen = {0}
    q = deque([0])
    while q:
        u = q.popleft()
        for g in gens:
            v = g[u]
            if v not in seen:
                seen.add(v)
                q.append(v)
    return len(seen) == n


def riemann_hurwitz_genus(perms: list[tuple[int, ...]]) -> int:
    n = len(perms[0])
    total_ind = sum(index_of(p) for p in perms)
    diff = total_ind - 2 * (n - 1)
    assert diff % 2 == 0
    return diff // 2


def verify_genus_zero_system(perms: list[tuple[int, ...]]) -> tuple[bool, int]:
    n = len(perms[0])
    ident = tuple(range(n))
    prod = ident
    for p in perms:
        prod = compose(prod, p)
    if prod != ident or not is_transitive(perms, n):
        return False, -1
    g = riemann_hurwitz_genus(perms)
    return (g == 0), g


def generated_group_order(gens: list[tuple[int, ...]], max_size: int = 5000) -> int:
    n = len(gens[0])
    ident = tuple(range(n))
    seen = {ident}
    q = deque([ident])
    while q:
        cur = q.popleft()
        for g in gens:
            nxt = compose(g, cur)
            if nxt not in seen:
                seen.add(nxt)
                if len(seen) > max_size:
                    return -1
                q.append(nxt)
    return len(seen)


def psl2p_mobius_gens(p: int) -> list[tuple[int, ...]]:
    # Action on P^1(F_p) = {0, 1, ..., p-1, inf}, where inf is encoded as p.
    x1 = tuple((z + 1) % p for z in range(p)) + (p,)
    x2_list = []
    for z in range(p + 1):
        if z == 0:
            x2_list.append(p)
        elif z == p:
            x2_list.append(0)
        else:
            x2_list.append((-pow(z, p - 2, p)) % p)
    x2 = tuple(x2_list)
    x3 = invert(compose(x1, x2))
    return [x1, x2, x3]


def main() -> None:
    # 1. Missing exclusion of cyclic simple groups C_p renders literal claim false.
    primes_cp = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    for p in primes_cp:
        x1 = tuple((i + 1) % p for i in range(p))
        x2 = invert(x1)
        ok, g = verify_genus_zero_system([x1, x2])
        assert ok and g == 0
    print(f"[1] Unexcluded cyclic simple factors C_p: verified g=0 for {len(primes_cp)} primes (construction holds for all primes).")

    # 2. Missing exclusion of alternating groups A_n renders literal claim false.
    for n in range(5, 21):
        x1 = (1, 0) + tuple(range(2, n))
        x2 = (0,) + tuple(range(2, n)) + (1,)
        x3 = invert(compose(x1, x2))
        ok, g = verify_genus_zero_system([x1, x2, x3])
        assert ok and g == 0
        if n in (5, 6):
            assert generated_group_order([x1, x2]) == math.factorial(n)
    print("[2] Unexcluded alternating factors A_n (in S_n): verified g=0 for all n in [5, 20] (construction holds for all n >= 5).")

    # 3. Non-alternating simple groups PSL(2, p) on P^1(F_p) and Galois ambiguity.
    primes_psl = [5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]
    genus0_psl = []
    for p in primes_psl:
        gens = psl2p_mobius_gens(p)
        ok, g = verify_genus_zero_system(gens)
        if ok:
            order = generated_group_order(gens)
            assert order == (p * (p * p - 1)) // 2
            genus0_psl.append((p, p + 1, order, g))
    assert [item[0] for item in genus0_psl] == [5, 7, 13]
    print(f"[3] PSL(2, p) on P^1(F_p) with g=0: {genus0_psl} (PSL(2,7) at deg=8, PSL(2,13) at deg=14).")

    # Regular (Galois) action genus for (2, 3, p) triple in PSL(2, p):
    for p in (7, 13):
        order = (p * (p * p - 1)) // 2
        total_ind = order // 2 + (2 * order) // 3 + ((p - 1) * order) // p
        g_galois = (total_ind - 2 * (order - 1)) // 2
        assert g_galois > 0
        print(f"    Galois-cover ambiguity: PSL(2,{p}) regular (2,3,{p}) action has genus g={g_galois} != 0.")

    # 4. Exact numeric verifier cutoff failure:
    # A cutoff at degree N_max=10 misses PSL(2,13) at deg=14; any finite N_max leaves PSL(2,p) for p > N_max unchecked.
    cutoff_missed = [item for item in genus0_psl if item[1] > 10]
    assert len(cutoff_missed) == 1 and cutoff_missed[0][0] == 13
    print(f"[4] Bounded exact_numeric_verifier at N_max=10 misses {cutoff_missed}; no finite N_max proves finiteness over all degrees.")


if __name__ == "__main__":
    main()
