import json

spec = {
    'id': 'BIO-10004',
    'statement': 'Origins of viruses (Virus World). Exactly how and when did different groups of viruses originate?',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/bio-10004',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    },
}

crit = spec['verification']['criteria'].lower()
stmt = spec['statement'].lower()

# Check 1: criteria name no measurable quantity, threshold, dataset, or metric
quant_terms = ['threshold', 'p-value', 'p <', 'dataset', 'accession', 'tree', 'divergence', 'mya', 'bootstrap', 'posterior', 'rmse', 'accuracy', 'score', 'ictv', 'genome']
found_quant = [t for t in quant_terms if t in crit]

# Check 2: criteria use a disjunction that lets the weaker branch satisfy stage two
weak_branch = ' or ' in crit and 'expert review' in crit

# Check 3: statement has no fixed target (which groups, what time resolution)
group_terms = ['retrovir', 'rna virus', 'dsdna', 'giant virus', 'phage', 'ssdna', 'riboviria', 'realm', 'baltimore']
found_groups = [t for t in group_terms if t in stmt]
time_terms = ['mya', 'billion', 'million', 'years', 'gya', 'ma ']
found_time = [t for t in time_terms if t in stmt]

# Check 4: adapter/verifier is a pending stub, so nothing executable exists
pending = 'pending' in spec['verification']['verifier_repo']

# Check 5: tier-3 requires wet-lab confirmation, but ancient origin events are not experimentally reproducible
# so the lab branch can only be satisfied by the 'expert review' escape hatch.
ancient_unrepeatable = 'how and when' in stmt and 'originate' in stmt

# Gameability: count of distinct, mutually incompatible origin hypotheses that all
# trivially pass an unconstrained check (virus-first, regressive/reduction, escape/progressive)
hypotheses = ['virus-first', 'regressive', 'escape']
pass_count = sum(1 for h in hypotheses if not found_quant)  # no quantitative filter rejects any

print('quantitative terms in criteria:', found_quant)
print('disjunctive expert-review escape hatch:', weak_branch)
print('virus groups named in statement:', found_groups)
print('time scale named in statement:', found_time)
print('verifier is pending stub:', pending)
print('ancient events not lab-reproducible:', ancient_unrepeatable)
print('incompatible hypotheses accepted by criteria: %d of %d' % (pass_count, len(hypotheses)))

assert not found_quant
assert weak_branch
assert not found_groups and not found_time
assert pending
assert pass_count == 3
print('PROOF: spec admits all mutually exclusive origin hypotheses; acceptance reduces to unspecified expert opinion.')
