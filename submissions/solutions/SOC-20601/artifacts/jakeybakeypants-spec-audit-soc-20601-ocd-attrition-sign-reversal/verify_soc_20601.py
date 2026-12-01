from math import comb, isclose

BASELINE = 24
ARM_SIZE = 200


def responds(score):
    return 100 * (BASELINE - score) >= 35 * BASELINE


def observed_counts(arm):
    return sum(responds(s) for s in arm if s is not None), sum(s is not None for s in arm)


def fisher_two_sided(a, n, b, m):
    total = a + b
    observed_weight = comb(n, a) * comb(m, b)
    weights = [comb(n, x) * comb(m, total - x) for x in range(max(0, total - m), min(n, total) + 1)]
    return sum(w for w in weights if w <= observed_weight) / comb(n + m, total)


def complete(arm, missing_responders):
    missing = arm.count(None)
    assert 0 <= missing_responders <= missing
    scores = iter([14] * missing_responders + [20] * (missing - missing_responders))
    return [next(scores) if s is None else s for s in arm]


def mask(completed, observed):
    return [None if o is None else s for s, o in zip(completed, observed, strict=True)]


def main():
    treated = [14] * 72 + [20] * 48 + [None] * 80
    control = [14] * 48 + [20] * 72 + [None] * 80
    assert len(treated) == len(control) == ARM_SIZE
    a, n = observed_counts(treated)
    b, m = observed_counts(control)
    p = fisher_two_sided(a, n, b, m)
    print(f'Observed response: treatment {a}/{n}, control {b}/{m}; follow-up {n / ARM_SIZE:.0%} in both arms')
    print(f'Complete-case contrast: {100 * (a / n - b / m):+.1f} percentage points; nominal Fisher p = {p:.6f}')
    assert p < 0.01

    contrasts = []
    for name, t_missing, c_missing in [('A', 60, 20), ('B', 8, 72)]:
        t = complete(treated, t_missing)
        c = complete(control, c_missing)
        assert mask(t, treated) == treated and mask(c, control) == control
        t_rate = sum(map(responds, t)) / ARM_SIZE
        c_rate = sum(map(responds, c)) / ARM_SIZE
        contrasts.append(t_rate - c_rate)
        print(f'Completion {name}: treatment {t_rate:.0%}, control {c_rate:.0%}; all-randomized contrast {100 * contrasts[-1]:+.1f} percentage points')
    assert isclose(contrasts[0], 0.32) and isclose(contrasts[1], -0.20)

    lower = (a - b - control.count(None)) / ARM_SIZE
    upper = (a + treated.count(None) - b) / ARM_SIZE
    assert isclose(lower, -0.28) and isclose(upper, 0.52)
    print(f'Sharp bounds without missing-outcome assumptions: [{100 * lower:+.1f}, {100 * upper:+.1f}] percentage points')


if __name__ == '__main__':
    main()
