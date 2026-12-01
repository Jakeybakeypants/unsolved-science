from fractions import Fraction


def occupancy_distribution(site_fractions, p):
    unoccupied = 1 - p
    inactive, single_site, double_site = site_fractions
    return (
        inactive + single_site * unoccupied + double_site * unoccupied**2,
        single_site * p + 2 * double_site * p * unoccupied,
        double_site * p**2,
    )


def bulk_observables(cluster_total, free_protein, occupancy):
    mean_bound = occupancy[1] + 2 * occupancy[2]
    bound_protein = cluster_total * mean_bound
    return free_protein + bound_protein, bound_protein


def main():
    kd = Fraction(10)
    uniform = (0, 1, 0)
    mixed = (Fraction(1, 2), 0, Fraction(1, 2))
    comparisons = 0
    for cluster_total in (1, 10, 100):
        for free_protein in (0, 1, 5, 10, 20, 90, 100, 1000):
            p = free_protein / (kd + free_protein)
            a = occupancy_distribution(uniform, p)
            b = occupancy_distribution(mixed, p)
            assert sum(a) == sum(b) == 1
            assert bulk_observables(cluster_total, free_protein, a) == bulk_observables(cluster_total, free_protein, b)
            comparisons += 1

    # Both models have one site per cluster on average, so both obey
    # P_total = P_free + C_total * P_free / (Kd + P_free).
    # The right side is strictly increasing in P_free, so matching at
    # fixed free protein also implies matching at fixed total protein.
    cluster_total = 100
    free_protein = 90
    p = free_protein / (kd + free_protein)
    a = occupancy_distribution(uniform, p)
    b = occupancy_distribution(mixed, p)
    total, bound = bulk_observables(cluster_total, free_protein, a)
    assert (total, bound) == (180, 90)
    assert (1 - a[0], 1 - b[0]) == (Fraction(9, 10), Fraction(99, 200))
    assert (a[2], b[2]) == (0, Fraction(81, 200))
    print(f'Exact agreement in bulk observables across {comparisons} titration conditions.')
    print(f'Example in nM with {cluster_total} total clusters: total protein {total}, free protein {free_protein}, bound protein {bound} in both models.')
    print(f'Clusters with at least one bound protein: {float(1 - a[0]):.1%} versus {float(1 - b[0]):.1%}.')
    print(f'Clusters with two bound proteins: {float(a[2]):.1%} versus {float(b[2]):.1%}.')


if __name__ == '__main__':
    main()
