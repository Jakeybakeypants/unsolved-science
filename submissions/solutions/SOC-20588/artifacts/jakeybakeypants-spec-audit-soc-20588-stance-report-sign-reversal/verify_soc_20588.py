from fractions import Fraction as F


def audit_model(stance, false_positive, sensitivity):
    joint = {}
    report_rates = []
    for z in (0, 1):
        p, f, s = stance[z], false_positive[z], sensitivity[z]
        assert 0 < p < 1 and 0 < f < s < 1
        rate = (1 - p) * f + p * s
        report_rates.append(rate)
        joint[z, 0] = (1 - rate) / 2
        joint[z, 1] = rate / 2
    return joint, report_rates, stance[1] - stance[0]


def main():
    # Z is a randomized robot cue, and Y is a choice of a mentalistic explanation.
    # Stance probabilities are causal under the randomized assignment in each model.
    a = audit_model((F(1, 4), F(3, 4)), (F(1, 8), F(1, 8)), (F(7, 8), F(7, 8)))
    b = audit_model((F(3, 4), F(1, 4)), (F(1, 8), F(5, 8)), (F(3, 8), F(7, 8)))
    assert a[0] == b[0]
    assert sum(a[0].values()) == 1
    assert a[1] == b[1] == [F(5, 16), F(11, 16)]
    assert a[2] == F(1, 2) and b[2] == -F(1, 2)
    tv = sum(abs(a[0][cell] - b[0][cell]) for cell in a[0]) / 2
    assert tv == 0
    for (z, y), mass in sorted(a[0].items()):
        print(f'Both models: P(Z={z}, Y={y}) = {mass}')
    print(f'Exact total variation distance between observable laws: {tv}')
    print(f'Both models: causal effect on mentalistic reports = {a[1][1] - a[1][0]}')
    print(f'Causal effect on latent intentional stance: model A = {a[2]}, model B = {b[2]}')


if __name__ == '__main__':
    main()
