from fractions import Fraction

SLOW = Fraction(1, 20)
FAST = Fraction(1, 5)
OFFSETS = tuple(Fraction(i, 4) for i in (-2, -1, 0, 1, 2))


def observations(waning, cohort_shift):
    rows = []
    for years_since_dose in range(1, 21):
        for offset in OFFSETS:
            initial_log2_titer = 8 + cohort_shift * years_since_dose + offset
            survey_log2_titer = initial_log2_titer - waning * years_since_dose
            rows.append((years_since_dose, survey_log2_titer))
    return rows


def main():
    slow_rows = observations(SLOW, Fraction(0))
    fast_rows = observations(FAST, FAST - SLOW)
    assert slow_rows == fast_rows
    apparent_loss = (slow_rows[0][1] - slow_rows[-len(OFFSETS)][1]) / 19
    assert apparent_loss == SLOW
    slow_retention = 2.0 ** float(-10 * SLOW)
    fast_retention = 2.0 ** float(-10 * FAST)
    assert slow_retention - fast_retention > 0.45
    print(f'Exactly matching cross-sectional titer records: {len(slow_rows)} across 20 vaccination cohorts')
    print(f'Apparent cross-sectional decline in both models: {float(apparent_loss):.2f} log2 units per year')
    print(f'True within-person decline: {float(SLOW):.2f} versus {float(FAST):.2f} log2 units per year')
    print(f'Ten-year within-person titer retention: {slow_retention:.2%} versus {fast_retention:.2%}')
    print(f'Ten-year retention gap: {100 * (slow_retention - fast_retention):.2f} percentage points')


if __name__ == '__main__':
    main()
