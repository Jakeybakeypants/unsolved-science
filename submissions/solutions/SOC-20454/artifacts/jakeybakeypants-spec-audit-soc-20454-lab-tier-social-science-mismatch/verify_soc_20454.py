import math

SPEC = {
    'id': 'SOC-20454',
    'title': 'Analysis of concepts and laws determining science and technology development in the face of grand challenges',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'statement': 'Peer-reviewed open frontier (2019, 5 citations) in Business & Management > Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20454',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    },
}


def part_a():
    print('=== A. Static spec consistency checks ===')
    v = SPEC['verification']
    crit = v['criteria']
    flags = {}
    flags['lab_tier_on_social_science_topic'] = ('lab' in v['tier']) and SPEC['domain'] == 'Social Sciences'
    flags['lab_stage_is_optional_via_OR'] = ('lab confirmation or expert review' in crit)
    flags['verifier_is_pending_stub'] = 'pending' in v['verifier_repo']
    flags['digits_in_criteria'] = sum(ch.isdigit() for ch in crit)
    flags['has_threshold_word'] = any(w in crit.lower() for w in ('threshold', 'p<', 'p <', 'at least', 'quorum', 'rubric', 'majority'))
    stop = {'in', 'of', 'the', 'and', 'to', 'for', 'a'}
    tw = {w.lower() for w in SPEC['title'].split()} - stop
    sw = {w.strip('.,()>').lower() for w in SPEC['statement'].split()}
    flags['title_words_found_in_statement'] = sorted(tw & sw)
    for k, val in flags.items():
        print(f'  {k}: {val}')
    assert flags['lab_tier_on_social_science_topic']
    assert flags['lab_stage_is_optional_via_OR']
    assert flags['digits_in_criteria'] == 0 and not flags['has_threshold_word']
    assert flags['title_words_found_in_statement'] == []
    print('  -> statement states no concrete claim; criteria has no numeric acceptance rule.')


def accept_prob(k, m, q):
    return sum(math.comb(k, j) * q ** j * (1 - q) ** (k - j) for j in range(m, k + 1))


def part_b():
    print('\n=== B. Acceptance rate of a content-free submission vs unspecified review parameters ===')
    print('  Reviewer panel size k, required accepts m, per-reviewer accept prob q for a vacuous')
    print('  submission (e.g. restating the title). None of k, m, q is fixed by the criteria.')
    rows = []
    for k in range(1, 10):
        for m in range(1, k + 1):
            for q in (0.3, 0.5, 0.7):
                rows.append((accept_prob(k, m, q), k, m, q))
    rows.sort()
    lo, hi = rows[0], rows[-1]
    print(f'  strictest legal reading : k={lo[1]} m={lo[2]} q={lo[3]} -> P(pass)={lo[0]:.6f}')
    print(f'  most lenient legal read : k={hi[1]} m={hi[2]} q={hi[3]} -> P(pass)={hi[0]:.6f}')
    ratio = hi[0] / lo[0]
    print(f'  span of P(pass) over equally valid readings: {ratio:,.0f}x')
    assert ratio > 1e4
    k1 = accept_prob(1, 1, 0.7)
    print(f'  single-reviewer reading (k=1,m=1,q=0.7): P(pass)={k1:.2f} with no rubric')
    print('\n  Stage-2 is (lab OR expert review): P_stage2 = 1-(1-P_lab)(1-P_review)')
    for p_lab in (0.0, 0.01, 0.5):
        p_rev = accept_prob(3, 2, 0.5)
        p2 = 1 - (1 - p_lab) * (1 - p_rev)
        print(f'    P_lab={p_lab:.2f}, P_review={p_rev:.2f} -> P_stage2={p2:.3f} (never below P_review)')
        assert p2 >= p_rev
    print('  -> the advertised experimental lab confirmation is bypassable by the expert-review branch.')


if __name__ == '__main__':
    part_a()
    part_b()
    print('\nRESULT: spec is not identifiable; tier/adapter/domain mismatch and bypassable lab stage confirmed.')
