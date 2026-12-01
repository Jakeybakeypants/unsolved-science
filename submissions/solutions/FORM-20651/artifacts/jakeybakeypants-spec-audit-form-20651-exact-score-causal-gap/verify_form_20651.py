from fractions import Fraction

# Rows are baseline stratum, observed instruction, and observed binary score.
# Instruction 1 uses open problems; instruction 0 is the comparison.
rows = tuple((b, a, y) for b, a, successes in ((0, 0, 1), (0, 1, 2), (1, 0, 2), (1, 1, 3)) for y in [1] * successes + [0] * (4 - successes))


def observed_gain(data, baseline=None):
    means = []
    for arm in (0, 1):
        scores = [y for b, a, y in data if a == arm and (baseline is None or b == baseline)]
        means.append(Fraction(sum(scores), len(scores)))
    return means[1] - means[0]


def complete(maximize):
    # Complete each missing potential outcome to extremize the average effect.
    return tuple((b, a, y if a == 0 else int(not maximize), y if a == 1 else int(maximize)) for b, a, y in rows)


def observe(world):
    return tuple((b, a, y1 if a else y0) for b, a, y0, y1 in world)


def causal_effect(world):
    return Fraction(sum(y1 - y0 for b, a, y0, y1 in world), len(world))


low, high = complete(False), complete(True)
assert observe(low) == observe(high) == rows
pooled = observed_gain(rows)
stratified = tuple(observed_gain(rows, b) for b in (0, 1))
assert pooled == Fraction(1, 4) and stratified == (pooled, pooled)
lower, upper = causal_effect(low), causal_effect(high)
assert (lower, upper) == (Fraction(-3, 8), Fraction(5, 8))
print(f'Observed rows identical across worlds: {len(rows)} of {len(rows)}')
print(f'Exact observed gain: {pooled} pooled, {stratified[0]} in stratum 0, {stratified[1]} in stratum 1')
print(f'Sharp causal effect bounds without assignment assumptions: [{lower}, {upper}]')
print('The same exact positive score contrast is compatible with both harm and benefit.')