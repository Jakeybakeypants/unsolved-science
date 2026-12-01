from fractions import Fraction


def main():
    population = (100, 100)
    archived = (frozenset(range(10)), frozenset(range(20)))
    known_total = 60
    unlinked = known_total - sum(map(len, archived))
    gaps = set()
    endpoints = {}
    for x in range(unlinked + 1):
        allocation = (x, unlinked - x)
        if any(len(a) + m > n for a, m, n in zip(archived, allocation, population)):
            continue
        cases = tuple(a | frozenset(range(len(a), len(a) + m)) for a, m in zip(archived, allocation))
        observed = tuple(c & a for c, a in zip(cases, archived))
        counts = tuple(map(len, cases))
        assert observed == archived and sum(counts) == known_total
        gap = 100 * (Fraction(counts[0], population[0]) - Fraction(counts[1], population[1]))
        gaps.add(gap)
        endpoints[gap] = counts
    lo, hi = min(gaps), max(gaps)
    assert len(gaps) == 31 and (lo, hi) == (-40, 20)
    archive_gap = 100 * (Fraction(len(archived[0]), population[0]) - Fraction(len(archived[1]), population[1]))
    print('Synthetic witness: two populations of 100, fixed archive counts of 10 and 20, independently known total of 60 cases')
    print(f'Archive-only comparison: {archive_gap} percentage points (A minus B)')
    print(f'{len(gaps)} compatible allocations; sharp population gap bounds [{lo}, {hi}] percentage points')
    print(f'Opposite signs with identical evidence: case counts {endpoints[lo]} versus {endpoints[hi]}')


if __name__ == '__main__':
    main()
