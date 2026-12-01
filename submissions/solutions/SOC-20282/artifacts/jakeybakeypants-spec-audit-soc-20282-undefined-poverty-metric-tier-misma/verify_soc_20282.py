import math

# Pure standard library: no third-party imports are needed.

SPEC = {
    'id': 'SOC-20282',
    'title': 'Addressing the grand challenges of poverty with data-driven creative service offerings',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'statement': ('Peer-reviewed open frontier (2023, 28 citations) in Business & Management > '
                  'Information Systems & Digital Business. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20282',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
    'bounty': 0,
}


def fgt(incomes, z, alpha):
    n = len(incomes)
    s = 0.0
    for y in incomes:
        if y < z:
            s += ((z - y) / z) ** alpha if alpha > 0 else 1.0
    return s / n


def main():
    print('=== Part 1: the spec never defines the observable called poverty ===')
    z = 100.0
    baseline = [20, 20, 90, 90, 90, 95, 95, 95, 150, 200]
    # X: pushes near-line households just over the line, but the two poorest get poorer.
    iv_x = [5, 5, 101, 101, 101, 101, 101, 101, 150, 200]
    # Y: helps the poorest a lot, nobody crosses the line.
    iv_y = [60, 60, 90, 90, 90, 95, 95, 95, 150, 200]

    rows = {}
    for name, d in (('baseline', baseline), ('X_cross_line', iv_x), ('Y_help_poorest', iv_y)):
        rows[name] = tuple(fgt(d, z, a) for a in (0, 1, 2))
        print('%-15s headcount=%.4f gap=%.4f sq_gap=%.4f' % ((name,) + rows[name]))

    # Under headcount, X is much better than Y.
    x_beats_y_headcount = rows['X_cross_line'][0] < rows['Y_help_poorest'][0]
    # Under squared gap (severity), Y is better than X, and X is worse than baseline.
    y_beats_x_severity = rows['Y_help_poorest'][2] < rows['X_cross_line'][2]
    x_worse_than_base_severity = rows['X_cross_line'][2] > rows['baseline'][2]
    print('headcount ranks X better than Y :', x_beats_y_headcount)
    print('squared-gap ranks Y better than X:', y_beats_x_severity)
    print('X harms the poorest (sq_gap up vs baseline):', x_worse_than_base_severity)
    assert x_beats_y_headcount and y_beats_x_severity and x_worse_than_base_severity
    print('=> Rankings of the same two interventions flip depending on the unstated poverty')
    print('   metric (headcount vs FGT2). The spec fixes no metric, line, population or baseline,')
    print('   so a submitter can pick whichever metric makes an intervention look best.')

    print()
    print('=== Part 2: structural checks on the catalog entry ===')
    stmt = SPEC['statement'].lower()
    title_words = [w.strip(',.-').lower() for w in SPEC['title'].split() if len(w) > 5]
    shared = [w for w in title_words if w in stmt]
    print('long title words found in statement:', shared)
    assert 'poverty' not in stmt
    print('statement mentions poverty:', 'poverty' in stmt)

    numbers = [t for t in stmt.replace('(', ' ').replace(')', ' ').replace(',', ' ').split()
               if any(c.isdigit() for c in t)]
    print('numeric tokens in statement (year/citations only):', numbers)
    assert len(numbers) <= 2

    crit = SPEC['criteria'].lower()
    quantitative_terms = ['threshold', 'tolerance', 'metric', 'dataset', 'baseline', 'p-value',
                          'effect size', 'confidence', 'sample size', 'poverty line']
    present = [t for t in quantitative_terms if t in crit]
    print('quantitative acceptance terms in criteria:', present)
    assert not present

    lab_tier = SPEC['tier'] == 'tier3_hybrid_lab'
    wetlab_object = any(k in SPEC['title'].lower() + SPEC['statement'].lower()
                        for k in ('assay', 'cell', 'protein', 'compound', 'reaction', 'sample'))
    print('tier is lab-based:', lab_tier, '| any lab-testable object in spec:', wetlab_object)
    assert lab_tier and not wetlab_object
    print('domain:', SPEC['domain'], '/', SPEC['field'], '-> a lab-confirmation stage is undefined')

    print('verifier_repo is pending placeholder:', 'pending' in SPEC['verifier_repo'])
    assert 'pending' in SPEC['verifier_repo']
    print('adapter is protocol_peer_review: acceptance = human opinion, no machine-checkable pass/fail')

    print()
    print('=== Part 3: grading by a generic criterion cannot separate good from bad claims ===')
    # With no threshold or metric, any claim vector satisfies 'screening passed' if
    # the submitter chooses the metric post hoc.
    metrics = (0, 1, 2)
    claims = {'X': (iv_x, baseline), 'Y': (iv_y, baseline)}
    for cname, (after, before) in claims.items():
        improved = [a for a in metrics if fgt(after, z, a) < fgt(before, z, a)]
        print('claim %s improves under FGT alpha in %s' % (cname, improved))
        assert len(improved) >= 1
    print('Claim X (which worsens the poorest) still passes by choosing alpha=0 or 1;')
    print('nothing in the criteria forbids this post hoc metric choice.')
    print()
    print('RESULT: LOOPHOLE CONFIRMED (undefined poverty metric + tier/verifier mismatch)')


if __name__ == '__main__':
    main()
