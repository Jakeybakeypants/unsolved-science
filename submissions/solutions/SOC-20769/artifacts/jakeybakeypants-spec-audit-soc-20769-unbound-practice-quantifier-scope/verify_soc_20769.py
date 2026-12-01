from itertools import product


def audit():
    n = 8
    full = (1 << n) - 1
    counts = {(a, b): 0 for a, b in product((False, True), repeat=2)}
    for first, second in product(range(full + 1), repeat=2):
        # Each mask marks the contexts in which one practice qualifies.
        # Local: every context has some qualifying practice.
        local = (first | second) == full
        # Uniform: some single practice qualifies in every context.
        uniform = first == full or second == full
        counts[local, uniform] += 1

    split = (15, 240)
    assert (split[0] | split[1]) == full and full not in split
    total = sum(counts.values())
    local_only = counts[True, False]
    both = counts[True, True]
    assert total == 4 ** n
    assert counts[False, True] == 0
    assert local_only + both == 3 ** n == 6561
    assert both == 2 * 2 ** n - 1 == 511
    assert local_only == 6050
    print(f'Enumerated {total} Boolean incidence tables exactly.')
    print(f'Context-specific target passes: {local_only + both}')
    print(f'Uniform-practice target passes: {both}')
    print(f'Context-specific passes rejected by uniform target: {local_only}/{local_only + both}')
    print('Explicit witness: practice A covers contexts 1 to 4; practice B covers 5 to 8.')
    print('Witness verdicts: context-specific PASS; uniform FAIL.')
    print('Scope: specification counterexample, not a test of a deployed adapter.')


if __name__ == '__main__':
    audit()
