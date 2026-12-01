from fractions import Fraction as F

# G is group, A is corporate activism, and Y is a binary social outcome.
# U is an unobserved binary context variable. G and U are independent and balanced.
# Each model contains P(A=1 | G,U) and P(Y=1 | G,U,A).
# The outcome table is indexed by group, then U, then A.
randomized = (
    (F(1, 2), F(1, 2)),
    (((F('.35'), F('.55')), (F('.35'), F('.55'))),
     ((F('.50'), F('.60')), (F('.50'), F('.60')))),
)
confounded = (
    (F(1, 10), F(9, 10)),
    (((F('.29'), F('.01')), (F('.89'), F('.61'))),
     ((F('.475'), F('.375')), (F('.725'), F('.625')))),
)


def observed(model):
    propensity, outcome = model
    return {
        (g, a, y): sum(
            F(1, 4) * (propensity[u] if a else 1 - propensity[u])
            * (outcome[g][u][a] if y else 1 - outcome[g][u][a])
            for u in (0, 1)
        )
        for g in (0, 1) for a in (0, 1) for y in (0, 1)
    }


def contrasts(rate):
    overall = sum(rate[g, 1] - rate[g, 0] for g in (0, 1)) / 2
    gap = {a: abs(rate[1, a] - rate[0, a]) for a in (0, 1)}
    return overall, gap[1] - gap[0]


def intervention(model):
    _, outcome = model
    return {(g, a): sum(outcome[g][u][a] for u in (0, 1)) / 2
            for g in (0, 1) for a in (0, 1)}


def report(label, result):
    outcome, gap = result
    print(f'{label}: overall success change {100 * float(outcome):+.1f} pp; '
          f'absolute group gap change {100 * float(gap):+.1f} pp')


left, right = observed(randomized), observed(confounded)
assert sum(left.values()) == sum(right.values()) == 1
assert left == right and min(left.values()) > 0
print('Observed joint table (G, A, Y):', {k: str(v) for k, v in left.items()})
print('Maximum joint cell difference:', max(abs(left[k] - right[k]) for k in left))
rates = {(g, a): left[g, a, 1] / (left[g, a, 0] + left[g, a, 1])
         for g in (0, 1) for a in (0, 1)}
assert all(left[g, a, 0] + left[g, a, 1] == F(1, 4) for g, a in rates)
naive, effect_a, effect_b = map(contrasts, (rates, intervention(randomized), intervention(confounded)))
assert naive == effect_a == (F('.15'), F('-.10'))
assert effect_b == (F('-.19'), F('.18'))
report('Same observed contrast in both models', naive)
report('Policy effect in randomized model', effect_a)
report('Policy effect in confounded model', effect_b)
