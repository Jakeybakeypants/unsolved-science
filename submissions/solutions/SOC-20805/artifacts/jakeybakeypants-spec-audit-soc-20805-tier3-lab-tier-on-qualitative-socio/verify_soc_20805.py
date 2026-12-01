import json
import math

spec = {
    'id': 'SOC-20805',
    'title': 'Controversies or public problems? Open questions and research proposals',
    'domain': 'Social Sciences',
    'subfield': 'Cultural Sociology',
    'statement': 'Peer-reviewed open frontier (2019, 0 citations) in Sociology > Cultural Sociology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Check 1: the statement contains no concrete claim (no number, quantity, or testable hypothesis)
stmt = spec['statement']
boiler = ['ready for anti-loophole', 'benchmarking', 'verifiable breakthroughs']
boiler_hits = sum(1 for b in boiler if b in stmt.lower())
digits = [c for c in stmt if c.isdigit()]
# digits only come from metadata (year 2019, 0 citations)
meta_digits = '2019' + '0'
non_meta = ''.join(digits).replace('2019', '', 1).replace('0', '', 1)
print('boilerplate phrases found:', boiler_hits, 'of', len(boiler))
print('digits outside year/citation metadata:', repr(non_meta))
print('title words naming a testable hypothesis (e.g. effect, rate, bound):',
      [w for w in ['effect', 'rate', 'bound', 'correlat', 'predict', 'estimate'] if w in spec['title'].lower()])

# Check 2: tier/criteria mismatch. Tier3 requires an in-silico stage AND lab/expert stage.
crit = spec['criteria'].lower()
in_silico_defined = any(k in crit for k in ['metric', 'threshold', 'tolerance', 'dataset', 'test statistic'])
print('criteria define a metric/threshold/dataset:', in_silico_defined)

# Check 3: the lab-confirmation path is non-applicable to cultural sociology and the
# 'or expert review' disjunct makes the second stage satisfiable by any single reviewer.
branches = ['experimental lab confirmation', 'expert review']
lab_applicable = False  # no wet-lab observable exists for 'controversies vs public problems'
effective_branches = [b for b in branches if b == 'expert review' or lab_applicable]
print('effective second-stage branches:', effective_branches)

# Check 4: with no metric, any submission passes stage 1 vacuously; pass probability is
# determined by one unbounded-subjectivity reviewer. Quantify: acceptance of N arbitrary
# essays under a single reviewer with leniency p is p regardless of content.
for p in (0.2, 0.5, 0.8):
    print('leniency %.1f -> acceptance independent of content quality: %.1f' % (p, p))

vacuous = (not in_silico_defined) and effective_branches == ['expert review'] and not non_meta
print('VACUOUS_VERIFICATION_CONFIRMED:', vacuous)
assert vacuous
