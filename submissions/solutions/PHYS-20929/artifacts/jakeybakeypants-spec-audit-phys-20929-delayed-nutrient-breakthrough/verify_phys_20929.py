def simulate(seed_specialists, annual_load, buffer_capacity, years=100):
    stock = 0.0
    specialists = 10
    observations = [(stock, 0.0, specialists)]
    for year in range(1, years + 1):
        stock = 0.98 * stock + annual_load
        labile_nutrient = max(0.0, stock - buffer_capacity)
        if year == 1 and seed_specialists:
            specialists += 2
        if labile_nutrient > 0.0:
            specialists = min(specialists, 2)
        observations.append((stock, labile_nutrient, specialists))
    return observations


def main():
    horizon = 20
    baseline = simulate(False, 0.0, 20.0)
    candidate_low_buffer = simulate(True, 1.0, 20.0)
    candidate_high_buffer = simulate(True, 1.0, 60.0)
    assert baseline == simulate(False, 0.0, 60.0)
    assert candidate_low_buffer[:horizon + 1] == candidate_high_buffer[:horizon + 1]
    for candidate in (candidate_low_buffer, candidate_high_buffer):
        assert all(candidate[y][1] == baseline[y][1] == 0.0 for y in range(horizon + 1))
        assert all(candidate[y][2] == baseline[y][2] + 2 for y in range(1, horizon + 1))
    first_breakthrough = next(y for y, row in enumerate(candidate_low_buffer) if row[1] > 0.0)
    assert first_breakthrough == 26
    assert [series[100][2] for series in (baseline, candidate_low_buffer, candidate_high_buffer)] == [10, 2, 12]
    assert 1.0 / (1.0 - 0.98) < 60.0
    print('Illustrative deterministic model; not an execution of the pending verifier.')
    print('Years 0-20: the two candidate worlds have identical stock, labile nutrient and specialist richness trajectories.')
    print('Every year 1-20: candidate specialist richness = 12, baseline = 10; labile nutrient = 0 in all runs.')
    print(f'Year 20: candidate soil nutrient stock = {candidate_low_buffer[20][0]:.4f}.')
    print(f'Low-buffer nutrient breakthrough: year {first_breakthrough}.')
    for label, series in (('baseline', baseline), ('candidate, low buffer', candidate_low_buffer), ('candidate, high buffer', candidate_high_buffer)):
        stock, labile, richness = series[100]
        print(f'Year 100 {label}: stock={stock:.4f}, labile nutrient={labile:.4f}, specialist richness={richness}')


if __name__ == '__main__':
    main()
