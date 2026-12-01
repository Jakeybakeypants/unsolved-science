from math import exp, expm1, log1p


def novelty_probability(mass, draws):
    return -expm1(draws * log1p(-mass))


def main():
    # Five known codes, one code per independent response.
    # A uses only known codes. B adds 100 rare codes with total mass epsilon.
    # Given no rare draw, the full ordered corpus under B has exactly law A.
    n = 1000
    horizon = 1_000_000
    epsilon = 0.00001
    rare_codes = 100
    known = frozenset(range(5))
    corpus = tuple(i % len(known) for i in range(n))
    p_a = {code: 1 / len(known) for code in known}
    p_b = {code: (1 - epsilon) / len(known) for code in known}
    p_b.update({code: epsilon / rare_codes for code in range(5, 105)})
    assert abs(sum(p_b.values()) - 1) < 1e-12
    assert set(corpus) == known
    missing_a = set(p_a) - set(corpus)
    missing_b = set(p_b) - set(corpus)
    mass_a = sum(p_a[code] for code in missing_a)
    mass_b = sum(p_b[code] for code in missing_b)
    risk_a = novelty_probability(mass_a, horizon)
    risk_b = novelty_probability(mass_b, horizon)
    log_no_rare = n * log1p(-mass_b)
    no_rare = exp(log_no_rare)
    # B is a mixture of A and a law supported on corpora containing rare codes.
    tv = -expm1(log_no_rare)
    error_floor = no_rare / 2
    # Any resampling or permutation of this shared corpus stays inside it.
    resampling_new_codes = len(set(corpus) - known)
    assert resampling_new_codes == 0
    assert len(missing_a) == 0 and len(missing_b) == 100
    assert no_rare > 0.99 and error_floor > 0.495
    assert risk_a == 0 and risk_b > 0.9999
    print(f'Identical corpus: {n} responses, {len(known)} observed codes')
    print(f'New codes possible in a corpus-only resample: {resampling_new_codes}')
    print(f'Unseen population codes: A={len(missing_a)}, B={len(missing_b)}')
    print(f'Probability B yields no rare code in {n} responses: {no_rare:.9f}')
    print(f'Exact total variation between full corpus laws: {tv:.9f}')
    print(f'Equal-prior error floor for distinguishing A from B: {error_floor:.9f}')
    print(f'Chance of a code outside the corpus in the next {horizon} responses: A={risk_a:.9f}, B={risk_b:.9f}')


if __name__ == '__main__':
    main()
