from fractions import Fraction as F

# U is an unmeasured baseline factor, A is policy adoption,
# and Y is a binary innovation outcome. Tables are indexed by U, then A.
p_u = (F(1, 2), F(1, 2))
p_adopt = (F(1, 4), F(3, 4))
models = {
    'beneficial': ((F(7, 16), F(9, 16)), (F(7, 16), F(9, 16))),
    'harmful': ((F(5, 16), F(3, 16)), (F(13, 16), F(11, 16))),
}


def observed(risk):
    return tuple(
        sum(p_u[u] * (p_adopt[u] if a else 1 - p_adopt[u])
            * (risk[u][a] if y else 1 - risk[u][a]) for u in (0, 1))
        for a in (0, 1) for y in (0, 1)
    )


def intervention(risk):
    return tuple(sum(p_u[u] * risk[u][a] for u in (0, 1)) for a in (0, 1))


def main():
    joints = {name: observed(risk) for name, risk in models.items()}
    assert joints['beneficial'] == joints['harmful'] == (F(9, 32), F(7, 32), F(7, 32), F(9, 32))
    assert all(0 < p < 1 for p in p_adopt)
    for name, joint in joints.items():
        r0 = joint[1] / (joint[0] + joint[1])
        r1 = joint[3] / (joint[2] + joint[3])
        brier = (r0 * (1 - r0) + r1 * (1 - r1)) / 2
        do0, do1 = intervention(models[name])
        effect = do1 - do0
        assert effect == (F(1, 8) if name == 'beneficial' else F(-1, 8))
        print(f'{name}: joint P(A,Y) on 00,01,10,11 = {tuple(map(str, joint))}')
        print(f'  Observed risks: {r0}, {r1}; observed difference: {r1 - r0}; Bayes Brier loss: {brier}')
        print(f'  Interventional risks: {do0}, {do1}; average causal effect: {float(effect):+.1%}')
    tv = sum(abs(p - q) for p, q in zip(joints['beneficial'], joints['harmful'])) / 2
    print(f'Observational total variation: {tv}; causal effect gap: 25 percentage points')


if __name__ == '__main__':
    main()
