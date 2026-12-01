from math import comb


def all_compositions(n):
    return 1 if n == 0 else 1 << (n - 1)


def bounded_compositions(n, max_parts):
    if n == 0:
        return 1
    return sum(comb(n - 1, k - 1) for k in range(1, min(n, max_parts) + 1))


def audit(cutoff):
    checked = range(cutoff + 1)
    matches = sum(all_compositions(n) == bounded_compositions(n, cutoff) for n in checked)
    assert matches == len(checked)
    first_miss = cutoff + 1
    gap = all_compositions(first_miss) - bounded_compositions(first_miss, cutoff)
    assert gap == 1
    print(f'Exact prefix equality: {matches}/{len(checked)} counts match for n=0 through {cutoff}')
    print(f'Universal equality is false: first mismatch at n={first_miss}, exact difference={gap}')
    print(f'The omitted composition at the first mismatch is the tuple of {first_miss} ones')
    n = 4 * cutoff
    total = all_compositions(n)
    omitted = total - bounded_compositions(n, cutoff)
    assert 100 * omitted > 99 * total
    print(f'At n={n}, the bounded class omits {omitted}/{total} of the unrestricted class (over 99 percent)')


if __name__ == '__main__':
    print('Specification witness using integer composition counts, not a run of the pending adapter')
    audit(64)
