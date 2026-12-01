from fractions import Fraction
from math import log
from random import Random


def recovered_means(abundance, recovery):
    return tuple(n * q for n, q in zip(abundance, recovery))


def poisson(rng, mean):
    elapsed = 0.0
    count = 0
    while True:
        elapsed += rng.expovariate(1.0)
        if elapsed > mean:
            return count
        count += 1


def sample(means, seed, units):
    rng = Random(seed)
    return [tuple(poisson(rng, float(m)) for m in means) for _ in range(units)]


def log_loss(counts, p):
    a = sum(x for x, _ in counts)
    b = sum(y for _, y in counts)
    return -(a * log(p) + b * log(1 - p)) / (a + b)


def main():
    abundance_a = (400, 100)
    abundance_b = (100, 400)
    means_a = recovered_means(abundance_a, (Fraction(1, 5), Fraction(1, 5)))
    means_b = recovered_means(abundance_b, (Fraction(4, 5), Fraction(1, 20)))
    assert means_a == means_b == (80, 20)
    p_a = Fraction(abundance_a[0], sum(abundance_a))
    p_b = Fraction(abundance_b[0], sum(abundance_b))
    assert p_b < Fraction(1, 2) < p_a

    # Poisson thinning gives independent recovered counts with these means.
    # Equal means imply equal joint laws, not just equal seeded realizations.
    counts_a = sample(means_a, 20866, 256)
    counts_b = sample(means_b, 20866, 256)
    assert counts_a == counts_b
    predictor = float(p_a)
    baseline_loss = log_loss(counts_a, 0.5)
    candidate_loss = log_loss(counts_a, predictor)
    assert candidate_loss == log_loss(counts_b, predictor)
    assert baseline_loss - candidate_loss > 0.15
    error_b = abs(p_a - p_b)
    assert error_b == Fraction(3, 5)

    print('Recovered Poisson means in both worlds: A=80, B=20')
    print('Total variation between joint recovered-count laws: 0 (exact)')
    print(f'True pre-recovery A shares: {float(p_a):.2f} and {float(p_b):.2f}')
    print(f'Fixed-seed fossil log loss: baseline={baseline_loss:.6f}, candidate={candidate_loss:.6f} nats/fossil')
    print(f'Candidate improvement in either world: {baseline_loss - candidate_loss:.6f} nats/fossil')
    print(f'If the candidate reports its fossil prediction as the pre-recovery share, its error in world B is {float(error_b):.2f} and it names the wrong majority form.')


if __name__ == '__main__':
    main()
