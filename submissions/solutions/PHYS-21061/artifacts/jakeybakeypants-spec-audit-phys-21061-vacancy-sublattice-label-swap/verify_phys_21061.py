from math import exp

BOLTZMANN_EV_PER_K = 8.617333262145e-5


def vacancy_probability(cost_ev, temperature_k):
    weight = exp(-cost_ev / (BOLTZMANN_EV_PER_K * temperature_k))
    return weight / (1.0 + weight)


def main():
    # Two equally numerous, chemically distinct sublattices in an ordered alloy.
    # Use independent sites and effective vacancy costs at fixed reservoir conditions.
    # The occupied state has unit weight on both sublattices.
    reference_costs = (0.8, 1.2)
    swapped_costs = (1.2, 0.8)
    largest_bulk_error = 0.0
    print('T (K) | reference bulk | swapped bulk | reference A/B | swapped A/B')
    for temperature_k in (600, 800, 1000, 1200):
        ref_a, ref_b = [vacancy_probability(cost, temperature_k) for cost in reference_costs]
        swap_a, swap_b = [vacancy_probability(cost, temperature_k) for cost in swapped_costs]
        ref_bulk = (ref_a + ref_b) / 2.0
        swap_bulk = (swap_a + swap_b) / 2.0
        largest_bulk_error = max(largest_bulk_error, abs(ref_bulk - swap_bulk))
        print(f'{temperature_k:5d} | {ref_bulk:14.8e} | {swap_bulk:12.8e} | {ref_a / ref_b:13.4g} | {swap_a / swap_b:11.4g}')
        assert ref_a > ref_b and swap_a < swap_b
        if temperature_k == 1000:
            error_factor = ref_a / swap_a
            assert error_factor > 100.0
    assert largest_bulk_error == 0.0
    print(f'Maximum absolute bulk residual: {largest_bulk_error:.1e}')
    print(f'At 1000 K the swapped model underpredicts A vacancies and overpredicts B vacancies by a factor of {error_factor:.2f} each.')
    print('Bulk equality holds at every temperature because the swap only permutes the terms in the mean.')


if __name__ == '__main__':
    main()
