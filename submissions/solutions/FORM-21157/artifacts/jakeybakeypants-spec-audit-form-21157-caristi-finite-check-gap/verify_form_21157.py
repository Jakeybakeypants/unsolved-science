from fractions import Fraction


def main():
    sample_count = 4096
    inputs = tuple(Fraction(i - sample_count // 2, 3) for i in range(sample_count))
    cutoff = max(inputs) + 2

    def potential(x):
        return max(0, cutoff - x)

    def caristi_map(x):
        return x + min(1, potential(x))

    def translation(x):
        return x + 1

    def transcript(mapping):
        records = []
        for x in inputs:
            y = mapping(x)
            step = abs(y - x)
            drop = potential(x) - potential(y)
            records.append((x, y, potential(x), potential(y), step, drop))
        return records

    valid_records = transcript(caristi_map)
    invalid_records = transcript(translation)
    assert valid_records == invalid_records
    assert all(step == drop == 1 for _, _, _, _, step, drop in invalid_records)

    valid_step = abs(caristi_map(cutoff) - cutoff)
    invalid_step = abs(translation(cutoff) - cutoff)
    invalid_drop = potential(cutoff) - potential(translation(cutoff))
    assert valid_step == 0 and invalid_step == 1 and invalid_drop == 0
    print(f'Exact matching records: {len(valid_records)} of {sample_count}')
    print(f'Exact sampled Caristi inequalities passed by each map: {sample_count} of {sample_count}')
    print(f'At x = {cutoff}, the Caristi map has fixed-point residual {valid_step}')
    print(f'At the same x, translation has step {invalid_step} and potential drop {invalid_drop}')
    print('For every real x the translation residual is 1, so it has zero fixed points.')


if __name__ == '__main__':
    main()
