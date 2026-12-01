from math import isclose, log2, sqrt

# Two beam ports coupled to four lossless phase elements.
# U has orthonormal columns; H = U^T diag(phases) U is a contraction.
u = ((0.5, 0.5), (0.5, 0.5), (0.5, -0.5), (0.5, -0.5))


def transfer(phases):
    assert all(isclose(abs(p), 1.0, abs_tol=1e-12) for p in phases)
    return tuple(tuple(sum(row[i] * p * row[j] for row, p in zip(u, phases))
                       for j in range(2)) for i in range(2))


def metrics(h, snr):
    desired = tuple(abs(h[j][j]) ** 2 for j in range(2))
    leakage = tuple(abs(h[1 - j][j]) ** 2 for j in range(2))
    det = h[0][0] * h[1][1] - h[0][1] * h[1][0]
    trace = sum(abs(x) ** 2 for row in h for x in row)
    rate = log2(1 + snr * trace + snr ** 2 * abs(det) ** 2)
    rank = 2 if abs(det) > 1e-12 else int(trace > 1e-12)
    return desired, leakage, rate, rank


def main():
    for i in range(2):
        for j in range(2):
            assert sum(row[i] * row[j] for row in u) == int(i == j)
    z = complex(0.4, sqrt(1 - 0.4 ** 2))
    snr = 100.0
    baseline = metrics(transfer((z, z.conjugate(), z, z.conjugate())), snr)
    candidate = metrics(transfer((1, 1, 1, -1)), snr)
    for label, (desired, leakage, rate, rank) in (('baseline', baseline), ('candidate', candidate)):
        fractions = tuple(round(l / (d + l), 6) for d, l in zip(desired, leakage))
        print(f'{label}: mean desired power={sum(desired) / 2:.6f}, wrong-port power fractions={fractions}, rank={rank}, joint-decoding rate={rate:.6f} bit/s/Hz')
    gains = tuple(c / b - 1 for c, b in zip(candidate[0], baseline[0]))
    print(f'Desired power increases by {100 * min(gains):.2f}% on both routes; rate drops by {baseline[2] - candidate[2]:.6f} bit/s/Hz.')
    assert all(isclose(gain, 0.5625) for gain in gains)
    assert baseline[1] == (0.0, 0.0) and candidate[1] == (0.25, 0.25)
    assert baseline[3] == 2 and candidate[3] == 1
    assert candidate[2] < baseline[2]


if __name__ == '__main__':
    main()
