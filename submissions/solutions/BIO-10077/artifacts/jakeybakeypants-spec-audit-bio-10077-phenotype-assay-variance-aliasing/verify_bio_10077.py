def covariance(visits, replicates, biological_variance, assay_variance):
    observations = [(t, r) for t in range(visits) for r in range(replicates)]
    return [[1 + biological_variance * (t == u) + assay_variance * (i == j)
             for j, (u, _) in enumerate(observations)]
            for i, (t, _) in enumerate(observations)]


def main():
    visits = 20
    fluctuating = covariance(visits, 1, 1, 0)
    stable = covariance(visits, 1, 0, 1)
    gap = max(abs(a - b) for row_a, row_b in zip(fluctuating, stable)
              for a, b in zip(row_a, row_b))
    assert gap == 0
    print(f'{visits} visits, one reading per visit: maximum covariance difference = {gap}.')
    print('Equal means and covariances imply identical joint Gaussian laws: KL divergence = 0.')
    print('True within-individual temporal variance: fluctuating = 1, stable = 0.')
    print('True cross-visit phenotype correlation: fluctuating = 0.5, stable = 1.0.')
    a = covariance(visits, 2, 1, 0)[0][1]
    b = covariance(visits, 2, 0, 1)[0][1]
    assert (a, b) == (2, 1)
    print(f'Same-state replicate covariance: fluctuating = {a}, stable = {b}.')


if __name__ == '__main__':
    main()
