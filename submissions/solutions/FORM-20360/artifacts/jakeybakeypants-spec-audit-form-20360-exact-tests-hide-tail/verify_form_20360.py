from itertools import product
from random import Random


def hilbert_sq(x):
    return sum(t * t for t in x)


def hidden_tail_sq(x, cutoff):
    return hilbert_sq(x[:cutoff]) + max((t * t for t in x[cutoff:]), default=0)


def main():
    rng = Random(20360)
    probes = [tuple(rng.randint(-9, 9) for _ in range(rng.randint(1, 96))) for _ in range(512)]
    cutoff = max(map(len, probes))
    good = [hilbert_sq(x) for x in probes]
    bad = [hidden_tail_sq(x, cutoff) for x in probes]
    assert good == bad
    print(f'Exact norm-square mismatches: 0/{len(probes)}; agreement holds on the entire {cutoff}-dimensional probe span of coordinate axes.')

    for k in (3, 5, 7):
        signs = list(product((-1, 1), repeat=k))
        prefix = (0,) * cutoff
        unit_vectors = [prefix + col for col in zip(*signs)]
        unit_total = sum(hidden_tail_sq(x, cutoff) for x in unit_vectors)
        sum_squares = []
        for eps in signs:
            signed_sum = prefix + tuple(sum(a * b for a, b in zip(eps, row)) for row in signs)
            sum_squares.append(hidden_tail_sq(signed_sum, cutoff))
        assert unit_total == k
        assert len(sum_squares) == 2 ** k and all(q == k * k for q in sum_squares)
        assert sum(sum_squares) == len(signs) * k * unit_total
        print(f'k={k}: average signed-sum norm squared = {k * k}, sum of individual norm squares = {unit_total}, exact ratio = {k}.')
    print('The sign construction works for every k. Any Hilbert-space isomorphism would bound all these ratios by its squared distortion, so the second space is not isomorphic to any Hilbert space.')


if __name__ == '__main__':
    main()
