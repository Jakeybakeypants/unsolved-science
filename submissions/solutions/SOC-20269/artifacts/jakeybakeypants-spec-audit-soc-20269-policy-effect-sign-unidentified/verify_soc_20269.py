from fractions import Fraction as F


def observed_and_causal(strata):
    # Each equally prevalent stratum supplies offer, no-offer success,
    # and offer success probabilities. Assignment uses only the stratum.
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    ate = F(0)
    weight = F(1, len(strata))
    for offer, y0, y1 in strata:
        assert 0 < offer < 1
        assert 0 < y0 < 1 and 0 < y1 < 1
        ate += weight * (y1 - y0)
        for a, pa, py in ((0, 1 - offer, y0), (1, offer, y1)):
            table[a, 1] += weight * pa * py
            table[a, 0] += weight * pa * (1 - py)
    return table, ate


benefit = [(F(1, 2), F(1, 4), F(3, 4))] * 2
harm = [(F(1, 8), F(7, 48), F(1, 48)), (F(7, 8), F(47, 48), F(41, 48))]
benefit_table, benefit_ate = observed_and_causal(benefit)
harm_table, harm_ate = observed_and_causal(harm)
assert benefit_table == harm_table
assert benefit_ate == F(1, 2) and harm_ate == -F(1, 8)

t = benefit_table
p_offer = t[1, 0] + t[1, 1]
p_no_offer = 1 - p_offer
rate_offer = t[1, 1] / p_offer
rate_no_offer = t[0, 1] / p_no_offer
association = rate_offer - rate_no_offer
# Consistency alone bounds the missing counterfactual means by 0 and 1.
lower = t[1, 1] - (t[0, 1] + p_offer)
upper = (t[1, 1] + p_no_offer) - t[0, 1]
assert association == F(1, 2)
assert (lower, upper) == (F(-1, 4), F(3, 4))
print('Identical observable joint probabilities in both models:')
for a in (0, 1):
    print(f'  offer={a}: not stably housed={t[a, 0]}, stably housed={t[a, 1]}')
print(f'Observed housing rates: offered={rate_offer}, not offered={rate_no_offer}')
print(f'Observed rate difference: {float(100 * association):+.1f} percentage points')
print(f'True offer effect in benefit model: {float(100 * benefit_ate):+.1f} percentage points')
print(f'True offer effect in harm model: {float(100 * harm_ate):+.1f} percentage points')
print(f'Sharp bounds without an assignment assumption: [{100 * float(lower):+.1f}, {100 * float(upper):+.1f}] percentage points')
