from math import fsum, sqrt


def collision(pair, restitution, reflect):
    u1, w1, u2, w2 = pair
    gn_in = u1 - u2
    assert gn_in < 0
    center = (u1 + u2) / 2
    gn_out = (-1 if reflect else 1) * restitution * gn_in
    return center + gn_out / 2, w1, center - gn_out / 2, w2


def energy(pair):
    return fsum(v * v for v in pair) / 2


def evaluated(pair, restitution, reflect):
    out = collision(pair, restitution, reflect)
    assert out[0] + out[2] == pair[0] + pair[2]
    assert out[1] == pair[1] and out[3] == pair[3]
    return energy(pair) - energy(out), -(out[0] - out[2]) / (pair[0] - pair[2])


def rmse(errors):
    return sqrt(fsum(x * x for x in errors) / len(errors))


def main():
    target_e = 0.75
    cases = []
    for i in range(1, 129):
        center = (i % 9 - 4) / 8
        gn_in = -i / 16
        cases.append((center + gn_in / 2, (i % 7 - 3) / 4,
                      center - gn_in / 2, (i % 11 - 5) / 8))
    expected_loss = [(1 - target_e ** 2) * (p[0] - p[2]) ** 2 / 4 for p in cases]
    print('Specification counterexample: hard-disk cooling benchmark, not a deployed verifier run')
    results = {}
    for name, restitution, reflect in [('baseline', 0.5, True),
                                       ('physical', target_e, True),
                                       ('wrong-sign', target_e, False)]:
        measured = [evaluated(p, restitution, reflect) for p in cases]
        loss_error = rmse([loss - ref for (loss, signed_e), ref in zip(measured, expected_loss)])
        signed_error = rmse([signed_e - target_e for loss, signed_e in measured])
        approaching = sum(signed_e < 0 for loss, signed_e in measured)
        results[name] = loss_error, signed_error, approaching
        print(f'{name}: energy-loss RMSE={loss_error:.9f}, signed restitution RMSE={signed_error:.9f}, still approaching={approaching}/{len(cases)}')
    assert results['wrong-sign'][0] == results['physical'][0] == 0 < results['baseline'][0]
    assert results['wrong-sign'][1] == 1.5 and results['wrong-sign'][2] == len(cases)
    assert results['physical'][2] == results['baseline'][2] == 0
    print('The wrong-sign rule strictly beats the baseline on cooling while violating contact separation in every case.')


if __name__ == '__main__':
    main()
