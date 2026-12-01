from math import sqrt
from random import Random
from statistics import fmean


def cases(seed, count):
    rng = Random(seed)
    return [0.5 + rng.random() for _ in range(count)]


def reference(stiffness):
    return sqrt(stiffness)


def baseline(stiffness):
    return 1.0 + 0.5 * (stiffness - 1.0)


def rmse(predict, inputs):
    return sqrt(fmean((predict(k) - reference(k)) ** 2 for k in inputs))


def main():
    public = cases(21011, 512)
    holdout = cases(21012, 512)
    assert len(set(public)) == len(public)
    assert not set(public).intersection(holdout)

    # Offline cache construction. The submitted predictor needs only this table.
    table = {k: reference(k) for k in public}

    def lookup(k):
        return table.get(k, 1.0)

    public_base = rmse(baseline, public)
    public_lookup = rmse(lookup, public)
    hidden_base = rmse(baseline, holdout)
    hidden_lookup = rmse(lookup, holdout)
    assert public_lookup == 0.0 < public_base
    assert hidden_lookup > 5.0 * hidden_base > 0.0
    print('Illustrative physics benchmark: unit-mass oscillator frequency')
    print(f'Public seed, 512 cases: baseline RMSE={public_base:.8f}; lookup RMSE={public_lookup:.8f}')
    print(f'Held-out seed, 512 disjoint cases: baseline RMSE={hidden_base:.8f}; lookup RMSE={hidden_lookup:.8f}')
    print(f'Lookup strictly beats the baseline on the public seed but has {hidden_lookup / hidden_base:.2f}x its RMSE on unseen inputs.')


if __name__ == '__main__':
    main()
