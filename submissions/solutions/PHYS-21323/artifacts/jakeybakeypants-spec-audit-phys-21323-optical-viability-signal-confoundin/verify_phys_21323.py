from fractions import Fraction
from statistics import mean


CONTROL_CELLS = 1000
SIGNAL_PER_CELL = 10
DOSES = range(5)
REPLICATE_OFFSETS = (-10, 0, 10)
BACKGROUNDS = (200, 240, 280, 320, 360)


def observe(cell_counts, signal_recovery):
    return tuple(
        tuple(background + count * SIGNAL_PER_CELL * recovery + offset
              for offset in REPLICATE_OFFSETS)
        for count, recovery, background in zip(
            cell_counts, signal_recovery, BACKGROUNDS, strict=True
        )
    )


def relative_signal(observations):
    net_signals = tuple(
        mean(row) - background
        for row, background in zip(observations, BACKGROUNDS, strict=True)
    )
    return tuple(signal / net_signals[0] for signal in net_signals)


def matched_standard_recovery(signal_recovery):
    reference_signal = CONTROL_CELLS * SIGNAL_PER_CELL
    measured = tuple(
        background + reference_signal * recovery
        for background, recovery in zip(BACKGROUNDS, signal_recovery, strict=True)
    )
    return tuple(
        (signal - background) / reference_signal
        for signal, background in zip(measured, BACKGROUNDS, strict=True)
    )


def main():
    loss_counts = (1000, 800, 600, 400, 200)
    stable_counts = (CONTROL_CELLS,) * len(DOSES)
    loss_recovery = (Fraction(1),) * len(DOSES)
    stable_recovery = tuple(Fraction(count, CONTROL_CELLS) for count in loss_counts)

    loss_observations = observe(loss_counts, loss_recovery)
    stable_observations = observe(stable_counts, stable_recovery)
    assert loss_observations == stable_observations
    inferred = relative_signal(loss_observations)
    assert inferred == relative_signal(stable_observations)

    corrected = []
    for counts, recovery in ((loss_counts, loss_recovery), (stable_counts, stable_recovery)):
        standard = matched_standard_recovery(recovery)
        corrected_curve = tuple(
            signal / factor for signal, factor in zip(inferred, standard, strict=True)
        )
        assert corrected_curve == tuple(Fraction(count, CONTROL_CELLS) for count in counts)
        corrected.append(corrected_curve)

    print(f'Identical raw readings: {len(DOSES) * len(REPLICATE_OFFSETS)} of {len(DOSES) * len(REPLICATE_OFFSETS)}')
    print('Dose  Apparent viable fraction  True fraction with loss  True fraction with attenuation')
    for dose, apparent, loss, stable in zip(DOSES, inferred, *corrected, strict=True):
        print(f'{dose:4d}  {float(apparent):24.0%}  {float(loss):23.0%}  {float(stable):30.0%}')
    gap = corrected[1][-1] - corrected[0][-1]
    assert gap == Fraction(4, 5)
    print(f'True high-dose fractions differ by {float(gap * 100):.0f} percentage points')
    print('A matrix-matched reference signal separates the two models in this example')


if __name__ == '__main__':
    main()
