from collections import Counter
from fractions import Fraction


def workload(run_lengths):
    return tuple(a for length in run_lengths for a in [2] * length + [0] * (2 * length))


def windows(trace, width):
    wrapped = trace + trace[:width - 1]
    return Counter(wrapped[i:i + width] for i in range(len(trace)))


def backlog(trace):
    q = 0
    values = []
    for arrivals in trace:
        q = max(0, q + arrivals - 1)
        values.append(q)
    assert q == 0
    return values


def main():
    k, n = 8, 64
    reference = workload([2 * k] * n)
    candidate = workload([(n + 1) * k] + [k] * (n - 1))
    assert len(reference) == len(candidate) == 3072
    load = Fraction(sum(reference), len(reference))
    assert load == Fraction(sum(candidate), len(candidate)) == Fraction(2, 3)
    distance = {}
    for width in range(1, k + 1):
        a, b = windows(reference, width), windows(candidate, width)
        distance[width] = Fraction(sum(abs(a[w] - b[w]) for w in a.keys() | b.keys()), 2 * len(reference))
    assert all(value == 0 for value in distance.values())
    qr, qc = backlog(reference), backlog(candidate)
    mr, mc = Fraction(sum(qr), len(qr)), Fraction(sum(qc), len(qc))
    assert (max(qr), max(qc)) == (16, 520)
    assert (mr, mc) == (Fraction(16, 3), Fraction(268, 3))
    print(f'Both traces: {len(reference)} slots; offered load {load}; one service unit per slot')
    print('Exact cyclic window total variation by width:', ', '.join(f'{w}: {d}' for w, d in distance.items()))
    print(f'Peak backlog: {max(qr)} vs {max(qc)}; ratio {Fraction(max(qc), max(qr))}')
    print(f'Mean backlog: {mr} vs {mc}; ratio {mc / mr}')
    print('Exact window agreement does not certify queueing representativeness.')


if __name__ == '__main__':
    main()
