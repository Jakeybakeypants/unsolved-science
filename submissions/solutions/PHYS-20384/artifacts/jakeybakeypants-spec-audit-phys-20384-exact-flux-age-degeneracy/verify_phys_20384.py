from fractions import Fraction as Q


def observables(mass_edges, distance, normalization):
    flux_edges = tuple(m**4 / distance**2 for m in mass_edges)
    counts = tuple(normalization * (1 / lo - 1 / hi)
                   for lo, hi in zip(mass_edges, mass_edges[1:]))
    return flux_edges, counts


def main():
    # Masses are relative to the turnoff mass of the 12 Gyr model.
    # Use L proportional to m^4 and lifetime proportional to m^-3.
    # The observed upper main sequence has density normalization * m^-2.
    r = Q(24, 25)
    edges_a = (Q(7, 10), Q(4, 5), Q(9, 10), Q(1))
    edges_b = tuple(r * m for m in edges_a)
    distance_a = Q(10000)
    distance_b = r**2 * distance_a
    age_a = Q(12)
    age_b = age_a / r**3
    flux_a, count_a = observables(edges_a, distance_a, Q(2520))
    flux_b, count_b = observables(edges_b, distance_b, r * 2520)
    flux_residual = max(abs(a - b) for a, b in zip(flux_a, flux_b))
    count_residual = max(abs(a - b) for a, b in zip(count_a, count_b))
    age_gap = age_b - age_a
    fixed_distance_ratio = observables(edges_b, distance_a, r * 2520)[0][-1] / flux_a[-1]
    assert flux_residual == count_residual == 0
    assert count_a == count_b == (450, 350, 280)
    assert age_gap > Q(3, 2)
    assert fixed_distance_ratio == r**4 < 1
    print(f'Exact maximum flux-edge residual: {flux_residual}')
    print(f'Exact maximum expected-count residual: {count_residual}')
    print('Identical expected counts:', *(str(n) for n in count_a))
    print(f'Model A: age {age_a} Gyr, distance {distance_a} pc')
    print(f'Model B: age {age_b} Gyr ({float(age_b):.6f}), distance {distance_b} pc')
    print(f'Age gap: {age_gap} Gyr ({float(age_gap):.6f})')
    print(f'At a common distance, turnoff flux B/A = {fixed_distance_ratio}')
    print('All comparisons are exact; decimal ages are display only.')


if __name__ == '__main__':
    main()
