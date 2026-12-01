import math

statement = ("Peer-reviewed open frontier (2025, 6 citations) in Engineering > Civil & Structural Engineering. "
             "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
criteria = "Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline."
title = "Opening Letter of RILEM TC CSA: Calcium sulfoaluminate-based cement and concrete - Critical review and open questions"

# 1. Statement/criteria contain no physical quantity, unit, or threshold.
quantities = ['MPa', 'GPa', 'kg', 'CO2', 'ettringite', 'setting', 'strength', 'shrinkage', 'w/c', 'days', '%']
found = [q for q in quantities if q.lower() in (statement + criteria).lower()]
print('domain quantities named in statement+criteria:', found)

# 2. 'Public baseline' is undefined: any baseline value b is consistent.
# Model a trivial fixed-seed 'benchmark' that a contributor controls end to end.
def contributor_benchmark(seed, baseline_fn):
    # contributor chooses both the simulator and the baseline it is compared against
    state = seed
    vals = []
    for _ in range(100):
        state = (1103515245 * state + 12345) % (2**31)
        vals.append(state / 2**31)
    mean = sum(vals) / len(vals)
    return mean, baseline_fn(seed)

# Contributor picks a weak self-defined baseline (e.g. constant 0) and 'beats' it.
weak_baseline = lambda s: 0.0
res, base = contributor_benchmark(42, weak_baseline)
print('self-chosen baseline=%.3f, result=%.3f, beats baseline: %s' % (base, res, res > base))

# Same 'simulation' cannot be distinguished from a nonsense model: it has no link to CSA cement.
# Fixed-seed overfit: tune seed so result exceeds any chosen target.
target = 0.55
seed = next(s for s in range(100000) if contributor_benchmark(s, weak_baseline)[0] > target)
print('fixed seed %d gives score %.3f > target %.2f (seed-search overfit)' % (seed, contributor_benchmark(seed, weak_baseline)[0], target))

# 3. Verifier is pending and unfixed: compute is contributor_local, so results are unattested.
print('verifier_repo is verifiers/pending/phys-21278 -> no verifier exists; compute_runs_on=contributor_local')
print('title is a review letter (open questions), not a single quantitative problem: ', 'review' in title.lower())
