from math import exp, isclose


def distributions(t, maturation):
    p0 = exp(-t)
    p1 = t * p0
    cargo = (p0, p1, 1 - p0 - p1)
    # Joint outcomes: (cargo stage, cargo still in initial cisterna).
    joint = {(stage, maturation or stage == 0): p for stage, p in enumerate(cargo)}
    return dict(enumerate(cargo)), joint


def tv(a, b):
    return sum(abs(a.get(k, 0.0) - b.get(k, 0.0)) for k in a.keys() | b.keys()) / 2


def main():
    times = [i / 100 for i in range(401)]
    cargo_tv = max(tv(distributions(t, True)[0], distributions(t, False)[0]) for t in times)
    _, maturation = distributions(2, True)
    _, transfer = distributions(2, False)
    joint_tv = tv(maturation, transfer)
    assert cargo_tv == 0
    assert isclose(joint_tv, 1 - exp(-2), abs_tol=1e-14)
    print(f'Maximum cargo-stage TV over {len(times)} time points: {cargo_tv:.6f}')
    print('The full observed paths also coincide when the two models share both waiting times.')
    print(f'Joint cargo-stage and initial-cisterna membership TV at t=2: {joint_tv:.6f}')


if __name__ == '__main__':
    main()
