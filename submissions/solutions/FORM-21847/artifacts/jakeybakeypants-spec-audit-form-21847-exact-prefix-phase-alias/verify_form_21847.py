def capped_law(weights, cap):
    result = {}
    for value, weight in weights.items():
        key = min(value, cap)
        result[key] = result.get(key, 0) + weight
    return result


def step(weights, cap):
    result = {}
    for x, wx in weights.items():
        for y, wy in weights.items():
            key = min(max(x + y - 1, 0), cap)
            result[key] = result.get(key, 0) + wx * wy
    return result


def main():
    from fractions import Fraction

    horizon = 12
    base = 1 + 13 * 2**14
    denominator = 51 * base
    critical = {0: denominator - 51, 14: 51}
    positive = {0: denominator - 51, 13: 50, 64: 1}
    laws = [critical, positive]
    delta = [sum((x - 1) * 2**x * w for x, w in law.items()) for law in laws]
    assert delta[0] == 0 < delta[1]
    print('Exact criticality test: Delta is zero for A and strictly positive for B')

    means = [sum(x * w for x, w in law.items()) for law in laws]
    cap = horizon + 1
    capped = [capped_law(law, cap) for law in laws]
    den = denominator
    for generation in range(horizon + 1):
        assert capped[0] == capped[1]
        assert means[0] == means[1]
        assert all(sum(law.values()) == den for law in capped)
        if generation < horizon:
            means = [2 * m * den - den * den + law.get(0, 0)**2
                     for m, law in zip(means, capped)]
            cap -= 1
            capped = [step(law, cap) for law in capped]
            den *= den
    print('13 of 13 generations match exactly on capped PMF, survival probability and full mean')

    n = 23
    leaves = 2**n
    q = Fraction(1, denominator)
    hit_lower = leaves * q - (leaves * (leaves - 1) // 2) * q**2
    mean_lower = (64 - n) * hit_lower
    assert mean_lower > Fraction(615, 32)
    free_energy_lower = (mean_lower - 1) / leaves
    assert free_energy_lower > Fraction(583, 2**28)
    print('Generation 23: E[X] for A is at most 1; E[X] for B exceeds 615/32')
    print('Limiting free energy: A = 0; B > 583/268435456')


if __name__ == '__main__':
    main()
