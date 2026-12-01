from fractions import Fraction as F


def summarize(assignment, success):
    # U is an unobserved binary context with equal probabilities.
    # assignment[u] is P(A=1 | U=u).
    # success[u][a] is P(Y=1 | do(A=a), U=u).
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for u, p in enumerate(assignment):
        for a, weight in enumerate((1 - p, p)):
            q = success[u][a]
            joint[a, 0] += weight * (1 - q) / 2
            joint[a, 1] += weight * q / 2
    risks = tuple(sum(row[a] for row in success) / 2 for a in (0, 1))
    return joint, risks, risks[1] - risks[0]


positive = summarize(
    (F(1, 2), F(1, 2)),
    ((F(1, 4), F(3, 4)), (F(1, 4), F(3, 4))),
)
negative = summarize(
    (F(1, 8), F(7, 8)),
    ((F(5, 32), F(3, 32)), (F(29, 32), F(27, 32))),
)

j_pos, r_pos, d_pos = positive
j_neg, r_neg, d_neg = negative
assert j_pos == j_neg == {(0, 0): F(3, 8), (0, 1): F(1, 8), (1, 0): F(1, 8), (1, 1): F(3, 8)}
observed = j_pos[1, 1] / (j_pos[1, 0] + j_pos[1, 1]) - j_pos[0, 1] / (j_pos[0, 0] + j_pos[0, 1])
assert observed == d_pos == F(1, 2)
assert d_neg == -F(1, 16)
print('A=1: decentralized governance; Y=1: project success')
print('Shared exact P(A,Y):', ', '.join(f'{key}={value}' for key, value in j_pos.items()))
print(f'Exact observational risk difference in both models: {observed}')
print(f'Model 1 intervention risks A=0 and A=1: {r_pos[0]}, {r_pos[1]}; effect: +{d_pos}')
print(f'Model 2 intervention risks A=0 and A=1: {r_neg[0]}, {r_neg[1]}; effect: {d_neg}')
print('Identical observable distributions; opposite causal signs.')
