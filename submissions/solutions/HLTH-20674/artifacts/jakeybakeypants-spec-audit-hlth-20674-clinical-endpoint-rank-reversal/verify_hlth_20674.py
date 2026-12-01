from fractions import Fraction

N = 1000
BASELINE = 'continue drug, standard spacing'
SPACING = 'continue drug, altered spacing'
COMBINED = 'pause drug, altered spacing'
# Synthetic counts in equal-sized policy arms: antibody response, symptomatic infection, disease flare.
COUNTS = {
    BASELINE: (600, 200, 100),
    'pause drug, standard spacing': (720, 160, 230),
    SPACING: (700, 170, 100),
    COMBINED: (840, 120, 300),
}

def loss_rates(flare_weight):
    return {name: (infections + flare_weight * flares) / N
            for name, (_, infections, flares) in COUNTS.items()}

low = loss_rates(Fraction(1, 5))
high = loss_rates(Fraction(1))
response_gain = Fraction(COUNTS[COMBINED][0] - COUNTS[BASELINE][0], N)
threshold = Fraction(COUNTS[SPACING][1] - COUNTS[COMBINED][1],
                     COUNTS[COMBINED][2] - COUNTS[SPACING][2])

assert response_gain == Fraction(24, 100)
assert low[COMBINED] < min(value for name, value in low.items() if name != COMBINED)
assert high[SPACING] < min(value for name, value in high.items() if name != SPACING)
assert low[BASELINE] - low[COMBINED] == Fraction(4, 100)
assert high[COMBINED] - high[BASELINE] == Fraction(12, 100)
assert threshold == Fraction(1, 4)
print(f'Combined policy antibody-response gain over baseline: {100 * float(response_gain):+.1f} percentage points')
for weight, losses in [(Fraction(1, 5), low), (Fraction(1), high)]:
    print(f'Flare weight = {weight}; weighted loss per 100 people (lower is better):')
    for name, loss in losses.items():
        print(f'  {name}: {100 * float(loss):.1f}')
    print(f'  Winner: {min(losses, key=losses.get)}')
print(f'Exact combined-versus-spacing break-even flare weight: {threshold}')
print('Same outcome counts and baseline; changing only the unspecified scoring rule reverses the result.')
