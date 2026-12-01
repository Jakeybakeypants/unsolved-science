from fractions import Fraction

N = 10_000

def outcomes(cases):
    return bytes([1]) * cases + bytes(N - cases)

def risk(records):
    return Fraction(sum(records), len(records))

def world(untreated_post_cases):
    treated_pre = outcomes(1200)
    control_pre = outcomes(1200)
    control_post = outcomes(1200)
    treated_post_if_legal = outcomes(1000)
    treated_post_if_not_legal = outcomes(untreated_post_cases)
    observed = (treated_pre, treated_post_if_legal, control_pre, control_post)
    effect = risk(treated_post_if_legal) - risk(treated_post_if_not_legal)
    trend_gap = (risk(treated_post_if_not_legal) - risk(treated_pre)) - (risk(control_post) - risk(control_pre))
    return observed, effect, trend_gap

harm_obs, harm_effect, harm_gap = world(600)
benefit_obs, benefit_effect, benefit_gap = world(1400)
assert harm_obs == benefit_obs
pre_t, post_t, pre_c, post_c = map(risk, harm_obs)
did = (post_t - pre_t) - (post_c - pre_c)
assert did == Fraction(-2, 100)
assert harm_effect == Fraction(4, 100)
assert benefit_effect == Fraction(-4, 100)
assert did == harm_effect + harm_gap == benefit_effect + benefit_gap
print('All observed binary outcome records match across worlds.')
print(f'Observed risk: adopting {pre_t:.0%} -> {post_t:.0%}; comparison {pre_c:.0%} -> {post_c:.0%}')
print(f'Observed difference-in-differences: {100 * did:+.1f} percentage points in both worlds')
for label, effect, gap in [('Harm', harm_effect, harm_gap), ('Benefit', benefit_effect, benefit_gap)]:
    print(f'{label} world: untreated post risk {post_t - effect:.0%}; true effect {100 * effect:+.1f} pp; untreated trend gap {100 * gap:+.1f} pp')
