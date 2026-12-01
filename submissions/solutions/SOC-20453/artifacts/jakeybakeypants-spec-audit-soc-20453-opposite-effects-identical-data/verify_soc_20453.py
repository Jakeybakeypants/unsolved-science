def main():
    # Synthetic binary learning outcome with 100 learners per group.
    observed = [(1, 1)] * 80 + [(1, 0)] * 20 + [(0, 1)] * 20 + [(0, 0)] * 80
    rates = [sum(y for a, y in observed if a == arm) / 100 for arm in (0, 1)]
    print(f'Observed success: participants {rates[1]:.0%}, nonparticipants {rates[0]:.0%}')
    print(f'Observed gap: {100 * (rates[1] - rates[0]):+.0f} percentage points')
    effect_totals = []
    for label, missing_y0, missing_y1 in [('beneficial', 0, 1), ('harmful', 1, 0)]:
        population = [(a, missing_y0 if a else y, y if a else missing_y1) for a, y in observed]
        reconstructed = [(a, y1 if a else y0) for a, y0, y1 in population]
        assert reconstructed == observed
        total = sum(y1 - y0 for a, y0, y1 in population)
        effect_totals.append(total)
        print(f'{label.capitalize()} world: all {len(reconstructed)} observed rows match, true average effect {100 * total / len(population):+.0f} percentage points')
    assert effect_totals == [160, -40]
    print('Identical observed data admit a 100-percentage-point range between these causal effects.')


if __name__ == '__main__':
    main()
