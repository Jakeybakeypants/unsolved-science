import math
import random

# Stdlib-only reproduction (no numpy/scipy needed).

SPEC = {
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20496',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2012, 47 citations) in Medicine & Clinical Sciences > Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}


def p_from_chi2(x, df):
    if df == 1:
        return math.erfc(math.sqrt(max(x, 0.0) / 2.0))
    if df == 2:
        return math.exp(-max(x, 0.0) / 2.0)
    raise ValueError('df')


def chi2_table(rows):
    # rows: list of (cases, controls); Pearson chi-square for r x 2 table
    R = sum(r[0] for r in rows)
    S = sum(r[1] for r in rows)
    N = R + S
    x = 0.0
    for a, b in rows:
        n = a + b
        if n == 0:
            continue
        ea = n * R / N
        eb = n * S / N
        x += (a - ea) ** 2 / ea + (b - eb) ** 2 / eb
    return x, len(rows) - 1


def trend_p(a, b):
    # Cochran-Armitage additive trend test, scores 0,1,2 (a=cases, b=controls)
    n = [a[i] + b[i] for i in range(3)]
    R = sum(a)
    S = sum(b)
    N = R + S
    t = [0, 1, 2]
    sa = sum(t[i] * a[i] for i in range(3))
    sn = sum(t[i] * n[i] for i in range(3))
    sn2 = sum(t[i] ** 2 * n[i] for i in range(3))
    den = R * S * (N * sn2 - sn * sn)
    if den <= 0:
        return 1.0
    x = N * (N * sa - R * sn) ** 2 / den
    return p_from_chi2(x, 1)


def five_models(a, b):
    # Five equally 'reasonable' genetic models for HLA-DQ2.5 dosage
    ps = {}
    ps['additive_trend'] = trend_p(a, b)
    ps['dominant'] = p_from_chi2(*chi2_table([(a[0], b[0]), (a[1] + a[2], b[1] + b[2])]))
    ps['recessive'] = p_from_chi2(*chi2_table([(a[0] + a[1], b[0] + b[1]), (a[2], b[2])]))
    ps['genotypic_2df'] = p_from_chi2(*chi2_table([(a[i], b[i]) for i in range(3)]))
    ps['allelic'] = p_from_chi2(*chi2_table([
        (2 * a[0] + a[1], 2 * b[0] + b[1]),
        (a[1] + 2 * a[2], b[1] + 2 * b[2]),
    ]))
    return ps


def sim_counts(rng, n, q):
    c = [0, 0, 0]
    for _ in range(n):
        c[(rng.random() < q) + (rng.random() < q)] += 1
    return c


def main():
    # ---- Part 1: the criteria text contains no testable acceptance rule ----
    crit = SPEC['criteria']
    n_digits = sum(ch.isdigit() for ch in crit)
    print('Part 1: textual audit of verification block')
    print('  digits (thresholds / n / alpha / effect size) in criteria:', n_digits)
    print('  stage-2 is a disjunction (lab OR expert review):', ' or ' in crit)
    print('  verifier_repo is pending:', 'pending' in SPEC['verifier_repo'])
    print('  statement names a concrete HLA/celiac quantity:',
          any(k in SPEC['statement'] for k in ('HLA', 'DQ', 'celiac', 'dosage')))
    assert n_digits == 0 and ' or ' in crit

    # ---- Part 2: 'gene-dosage effect' is unidentifiable / conflated ----
    # Deterministic expected counts: het and hom carriers have IDENTICAL odds ratio (OR=5)
    # i.e. a purely DOMINANT effect with NO incremental dose effect.
    controls = [700, 250, 50]
    OR = [1, 5, 5]
    cases = [round(controls[i] * OR[i] * 0.2) for i in range(3)]
    ps = five_models(cases, controls)
    het_vs_hom = p_from_chi2(*chi2_table([(cases[1], controls[1]), (cases[2], controls[2])]))
    print('\nPart 2: dominant-only truth (OR het = OR hom = 5), cases=%s controls=%s' % (cases, controls))
    for k, v in ps.items():
        print('  %-15s p = %.3e' % (k, v))
    print('  direct het-vs-hom (true dose increment) p = %.3f (OR=1)' % het_vs_hom)
    print('  -> additive trend test says "gene-dosage effect" (p<1e-30) although the real dose increment is exactly zero')
    assert ps['additive_trend'] < 1e-10 and het_vs_hom > 0.99

    # ---- Part 3: unspecified model/test => inflated false-positive pass rate ----
    rng = random.Random(20496)
    q = 0.25
    n = 300
    reps = 1000
    single = 0
    anyhit = 0
    for _ in range(reps):
        a = sim_counts(rng, n, q)
        b = sim_counts(rng, n, q)
        p = five_models(a, b)
        if p['additive_trend'] < 0.05:
            single += 1
        if min(p.values()) < 0.05:
            anyhit += 1
    print('\nPart 3: pure-null data (no HLA effect at all), %d replicates, n=%d/%d' % (reps, n, n))
    print('  pre-specified single test, alpha=0.05 : false pass rate = %.3f' % (single / reps))
    print('  free choice among 5 models (best p)   : false pass rate = %.3f' % (anyhit / reps))
    assert anyhit / reps > single / reps + 0.04
    assert anyhit / reps > 0.09

    # ---- Part 4: fixed-seed shopping on null data ----
    found = None
    for seed in range(5000):
        r = random.Random(seed)
        a = sim_counts(r, n, q)
        b = sim_counts(r, n, q)
        p = trend_p(a, b)
        if p < 0.01:
            found = (seed, p, a, b)
            break
    print('\nPart 4: seed shopping on null data (no true effect)')
    if found:
        print('  seed=%d gives trend p=%.4f (cases=%s controls=%s): a "reproducible" dosage hit' % found)
    assert found is not None
    print('\nCONCLUSION: the spec fixes no dataset, genetic model, test, alpha, effect size, or seed policy,')
    print('and stage 2 is satisfiable by expert review alone, so a null result can be passed reproducibly.')


main()
