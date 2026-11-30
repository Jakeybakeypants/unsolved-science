from itertools import combinations
import math
import time


def prime_factors(m: int) -> list[int]:
    factors = []
    d = 2
    x = m
    while d * d <= x:
        if x % d == 0:
            factors.append(d)
            while x % d == 0:
                x //= d
        d += 1
    if x > 1:
        factors.append(x)
    return factors


def verify_cyclic_difference_set(v: int, D: set[int]) -> tuple[bool, int, int, int]:
    """Check whether D is a (v, k, lam)-difference set in Z_v and return (ok, k, lam, n=k-lam)."""
    k = len(D)
    counts = [0] * v
    for a in D:
        for b in D:
            if a != b:
                counts[(a - b) % v] += 1
    nonzero_counts = set(counts[1:])
    if len(nonzero_counts) != 1:
        return False, k, -1, -1
    lam = next(iter(nonzero_counts))
    n = k - lam
    return True, k, lam, n


def main() -> None:
    t0 = time.perf_counter()
    print("=== MATH-10023 Spec Audit: Lander's Conjecture ===")

    # 1. Trivial difference sets (k=0 and k=v) refute the unamended statement for ALL cyclic groups of order v >= 2
    counterexamples = 0
    sample_orders = [2, 3, 4, 5, 6, 8, 9, 12, 16]
    for v in sample_orders:
        for label, D in [("empty", set()), ("full", set(range(v)))]:
            ok, k, lam, n = verify_cyclic_difference_set(v, D)
            assert ok and n == 0
            for p in prime_factors(v):
                assert v % p == 0 and n % p == 0
                counterexamples += 1
                if v in (2, 4, 6):
                    print(
                        f"Counterexample (Z_{v}, D={label}): (v,k,lam)=({v},{k},{lam}), "
                        f"order n={n}, prime p={p} divides v and n, Sylow {p}-subgroup is cyclic."
                    )
    print(
        f"Verified {counterexamples} trivial counterexample instances across "
        f"sample cyclic groups v in {sample_orders} (holds for ALL v >= 2)."
    )

    # 2. Check nontrivial (2 <= k <= v-2) cyclic difference sets for 4 <= v <= 24 with gcd(v, n) > 1
    nontrivial_checked = 0
    nontrivial_hits = 0
    for v in range(4, 25):
        for k in range(2, v - 1):
            if (k * (k - 1)) % (v - 1) != 0:
                continue
            lam = (k * (k - 1)) // (v - 1)
            n = k - lam
            if math.gcd(v, n) > 1:
                for comb in combinations(range(v), k):
                    nontrivial_checked += 1
                    ok, _, _, _ = verify_cyclic_difference_set(v, set(comb))
                    if ok:
                        nontrivial_hits += 1
    print(
        f"Exhaustive nontrivial cyclic search (4 <= v <= 24, 2 <= k <= v-2, gcd(v,n) > 1): "
        f"checked {nontrivial_checked} candidate subsets, found {nontrivial_hits} counterexamples."
    )

    # 3. Verify circulant Hadamard matrix of order v=4 exists (trivial (4,1,0) difference set, n=1)
    row = [-1, 1, 1, 1]
    H = [[row[(j - i) % 4] for j in range(4)] for i in range(4)]
    is_hadamard = all(
        sum(H[i][m] * H[j][m] for m in range(4)) == (4 if i == j else 0)
        for i in range(4)
        for j in range(4)
    )
    ok4, k4, lam4, n4 = verify_cyclic_difference_set(4, {0})
    assert is_hadamard and ok4 and (k4, lam4, n4) == (1, 0, 1)
    print(
        f"Circulant Hadamard matrix of order v=4 verified (H*H^T = 4*I_4); "
        f"corresponds to trivial (4,1,0)-difference set of order n={n4}, gcd(4,1)={math.gcd(4, n4)}."
    )
    print(f"Completed in {time.perf_counter() - t0:.3f}s.")


if __name__ == "__main__":
    main()
