import math

# Stdlib-only repro (no numpy/scipy needed).
# Part 1: the verification criteria string has two valid parses that disagree.
# Part 2: 'favourable outcome' has no endpoint/denominator, so one fixed cohort
#         is both 'favourable' and 'unfavourable' depending on unstated choices.

print('=== PART 1: logical ambiguity in verification.criteria ===')
print('Criteria: Two-stage validation: in-silico/analytical screening followed by')
print('experimental lab confirmation or expert review.')


def parse_a(screen, lab, expert):
    # (screening followed by lab) OR expert review
    return (screen and lab) or expert


def parse_b(screen, lab, expert):
    # screening followed by (lab OR expert review)
    return screen and (lab or expert)


disagree = []
for s in (False, True):
    for l in (False, True):
        for e in (False, True):
            a = parse_a(s, l, e)
            b = parse_b(s, l, e)
            if a != b:
                disagree.append((s, l, e, a, b))
print('Input combos where the two readings disagree:', len(disagree), 'of 8')
for s, l, e, a, b in disagree:
    print('  screen=%s lab=%s expert=%s -> parseA=%s parseB=%s' % (s, l, e, a, b))
assert len(disagree) == 2
print('A submission with NO screening and only an expert opinion passes parse A but fails parse B.')

print()
print('=== PART 2: unidentifiable endpoint for "favourable outcomes" ===')
# One fixed hypothetical operated cohort of venous TOS (first-rib resection).
# The spec fixes none of these quantities, so any values are admissible.
N = 100
lost = 10             # no follow-up at all
clin_only = 15        # clinical follow-up, no venous imaging
imaged = 75           # venous imaging at last follow-up
patent = 60           # patent among imaged
followed = N - lost   # 90
symptom_free = 63     # among followed
improved_or_free = 81 # among followed (includes symptom_free)
assert lost + clin_only + imaged == N


def wilson_lower(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - m) / d


endpoints = [
    ('patency | imaged only (per-protocol)', patent, imaged),
    ('patency, missing = failure (ITT)', patent, N),
    ('patency, unimaged-but-followed = patent', patent + clin_only, followed),
    ('symptom-free | followed', symptom_free, followed),
    ('improved-or-free | followed', improved_or_free, followed),
    ('improved-or-free, missing = failure (ITT)', improved_or_free, N),
    ('symptom-free, missing = failure (ITT)', symptom_free, N),
]

THRESH = 0.80  # 'favourable' is never quantified; 80% is a typical choice
print('%-45s %6s %7s %7s  %s' % ('endpoint', 'k/n', 'rate', 'WilsLB', 'favourable@80%?'))
verdicts = set()
rates = []
for name, k, n in endpoints:
    r = k / n
    lb = wilson_lower(k, n)
    v = r >= THRESH
    verdicts.add(v)
    rates.append(r)
    print('%-45s %3d/%3d %6.1f%% %6.1f%%  %s' % (name, k, n, 100 * r, 100 * lb, v))

print()
print('Spread of the headline success rate from the SAME cohort: %.1f%% to %.1f%%'
      % (100 * min(rates), 100 * max(rates)))
print('Both verdicts reachable (favourable and not favourable):', verdicts == {True, False})
assert verdicts == {True, False}
assert max(rates) - min(rates) > 0.25

# Sweep thresholds: how many endpoints pass at each one
print()
print('Threshold sweep (number of 7 endpoints declared favourable):')
for t in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95):
    print('  threshold %.2f -> %d/7 pass' % (t, sum(1 for r in rates if r >= t)))

print()
print('RESULT: criteria are logically ambiguous and the target claim is unfalsifiable;')
print('an author can choose the endpoint/denominator/threshold after seeing data.')
