from fractions import Fraction


def make_world(untreated_if_treated, treated_if_untreated):
    untreated = [(0, int(i < 20), int(i < untreated_if_treated)) for i in range(100)]
    treated = [(1, int(i < treated_if_untreated), int(i < 10)) for i in range(100)]
    return untreated + treated


def observe(world):
    return [(a, y1 if a else y0) for a, y0, y1 in world]


def brier(records, probabilities):
    return sum((probabilities[a] - y) ** 2 for a, y in records) / len(records)


def causal_risk_difference(world):
    return Fraction(sum(y1 - y0 for _, y0, y1 in world), len(world))


benefit_world = make_world(5, 30)
harm_world = make_world(35, 5)
records = observe(benefit_world)
assert records == observe(harm_world)
pooled = {0: Fraction(15, 100), 1: Fraction(15, 100)}
conditional = {0: Fraction(20, 100), 1: Fraction(10, 100)}
baseline_score = brier(records, pooled)
model_score = brier(records, conditional)
assert baseline_score == Fraction(51, 400)
assert model_score == Fraction(1, 8)
assert model_score < baseline_score
benefit = causal_risk_difference(benefit_world)
harm = causal_risk_difference(harm_world)
assert benefit == Fraction(-7, 40) and harm == Fraction(1, 10)
print(f'Identical observed records in both worlds: {len(records)}')
print('Observed event risks: untreated 20%, treated 10%')
print(f'Brier loss: pooled baseline {float(baseline_score):.4f}, conditional predictor {float(model_score):.4f}')
print(f'True treatment risk difference in benefit world: {100 * float(benefit):+.1f} percentage points')
print(f'True treatment risk difference in harm world: {100 * float(harm):+.1f} percentage points')
