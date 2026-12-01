import math
from itertools import product

# Known exact cap set sizes r_3(n) for n = 0..6 (OEIS A003142);
# n >= 7 remains open.
KNOWN_EXACT = {0: 1, 1: 2, 2: 4, 3: 9, 4: 20, 5: 45, 6: 112}


def tautological_cap_set_size(n: int) -> int:
    """
    Loophole 1 (Formal/Algorithmic Tautology): A computable total function
    f(n) = max{|S| : S <= F_3^n, no 3-term arithmetic progression}
    literally answers 'What is the largest possible cap set, as a function of n?'
    and can be verified in Lean 4 / Coq without resolving any open bound.
    """
    if n == 0:
        return 1
    pts = list(product((0, 1, 2), repeat=n))
    idx = {p: i for i, p in enumerate(pts)}
    neg = [idx[tuple((3 - x) % 3 for x in p)] for p in pts]
    third = [
        [idx[tuple((-(a[d] + b[d])) % 3 for d in range(n))] for b in pts]
        for a in pts
    ]
    # By translation invariance, fix 0 in S; S \ {0} picks <= 1 from each {x, -x}.
    pairs = [(i, neg[i]) for i in range(1, len(pts)) if i < neg[i]]
    m = len(pairs)
    best = 1

    def dfs(pair_idx: int, chosen: list[int], forb: int) -> None:
        nonlocal best
        avail = 0
        for k in range(pair_idx, m):
            pa, pb = pairs[k]
            if not (((forb >> pa) & 1) and ((forb >> pb) & 1)):
                avail += 1
        if len(chosen) + avail <= best:
            return
        if pair_idx == m:
            best = len(chosen)
            return
        pa, pb = pairs[pair_idx]
        if not ((forb >> pa) & 1):
            nf = forb
            for x in chosen:
                nf |= 1 << third[x][pa]
            chosen.append(pa)
            dfs(pair_idx + 1, chosen, nf)
            chosen.pop()
        if not ((forb >> pb) & 1):
            nf = forb
            for x in chosen:
                nf |= 1 << third[x][pb]
            chosen.append(pb)
            dfs(pair_idx + 1, chosen, nf)
            chosen.pop()
        dfs(pair_idx + 1, chosen, forb)

    dfs(0, [0], 0)
    return best


def forward_differences(vals: list[int]) -> list[int]:
    row = list(vals)
    diffs = [row[0]]
    while len(row) > 1:
        row = [row[i + 1] - row[i] for i in range(len(row) - 1)]
        diffs.append(row[0])
    return diffs


def p6_interpolant(n: int, diffs: list[int]) -> int:
    """Unique degree-6 exact integer polynomial matching r_3(0..6)."""
    return sum(d * math.comb(n, k) for k, d in enumerate(diffs))


def q6_poisoned(n: int, diffs: list[int], c: int = 100) -> int:
    """Arbitrarily poisoned function matching all known ground truth n=0..6."""
    prod_term = 1
    for k in range(7):
        prod_term *= (n - k)
    return p6_interpolant(n, diffs) - c * prod_term


def verify_binary_cap_set(n: int) -> int:
    """Verify {0,1}^n is a cap set in F_3^n for small n (size 2^n)."""
    pts = list(product((0, 1), repeat=n))
    pt_set = set(pts)
    for i, a in enumerate(pts):
        for j in range(i + 1, len(pts)):
            b = pts[j]
            c = tuple((-(a[d] + b[d])) % 3 for d in range(n))
            assert c not in pt_set, f"3-AP found in {{0,1}}^{n}"
    return len(pts)


def main() -> None:
    print("=== MATH-10109 Spec Audit Verification ===")
    print("[1] Tautological exact solver (satisfies unconstrained 'function of n'):")
    for n in range(4):
        val = tautological_cap_set_size(n)
        assert val == KNOWN_EXACT[n]
        print(f"  n={n}: exact_tautology(n) = {val} (matches known r_3({n}) = {KNOWN_EXACT[n]})")

    diffs = forward_differences([KNOWN_EXACT[k] for k in range(7)])
    print("\n[2] Finite-ground-truth reward hacking against exact_numeric_verifier:")
    print(f"  Newton forward diffs on n=0..6: {diffs}")
    for n in range(7):
        p6 = p6_interpolant(n, diffs)
        q6 = q6_poisoned(n, diffs)
        assert p6 == KNOWN_EXACT[n] and q6 == KNOWN_EXACT[n]
        print(f"  n={n}: P6={p6}, Q6={q6}, known={KNOWN_EXACT[n]} (error=0)")

    for n in range(5):
        assert verify_binary_cap_set(n) == 2 ** n

    print("\n[3] Catastrophic failure outside verifiable finite horizon (n >= 7):")
    p6_7 = p6_interpolant(7, diffs)
    q6_7 = q6_poisoned(7, diffs)
    lb_7 = 2 * KNOWN_EXACT[6]
    print(f"  n=7:  Q6(7) = {q6_7} (< 0, invalid size!) while r_3(7) >= 2*r_3(6) = {lb_7}")
    print(f"        P6(7) = {p6_7}")
    p6_25 = p6_interpolant(25, diffs)
    lb_25 = 2 ** 25
    print(f"  n=25: P6(25) = {p6_25:,} << trivial {{0,1}}^25 cap set = {lb_25:,} (ratio={lb_25 / p6_25:.2f}x undercount)")
    assert q6_7 < 0 and p6_25 < lb_25
    print("\nCONCLUSION: Unconstrained 'function of n' + finite exact_numeric_verifier allows both tautological formalizations and 0-error polynomial exploits.")


if __name__ == "__main__":
    main()
