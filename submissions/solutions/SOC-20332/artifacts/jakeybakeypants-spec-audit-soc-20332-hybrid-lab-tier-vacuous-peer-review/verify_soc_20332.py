import json, math, itertools

SPEC = {
  'id': 'SOC-20332',
  'domain': 'Social Sciences',
  'statement': 'Peer-reviewed open frontier (2014, 17 citations) in Business & Management > Strategic Management. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
  'verification': {
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20332',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local'
  }
}

print('=== 1. Quantitative content of the spec ===')
text = SPEC['statement'] + ' ' + SPEC['verification']['criteria']
digits = [c for c in SPEC['verification']['criteria'] if c.isdigit()]
print('digits in verification.criteria:', len(digits))
for kw in ['threshold', 'metric', 'tolerance', 'rubric', 'quorum', 'reviewers', 'score', 'p-value', 'dataset']:
    print('  mentions %-10s: %s' % (kw, kw in text.lower()))
assert len(digits) == 0
assert not any(k in text.lower() for k in ['threshold', 'metric', 'rubric', 'quorum', 'score'])

print()
print('=== 2. Literal logic of criteria: S1 and (LAB or EXPERT) ===')
# S1 = 'reproducible in-silico/analytical screening' (no observable defined)
def passes(s1, lab, expert):
    return s1 and (lab or expert)

rows = list(itertools.product([False, True], repeat=3))
ok = [r for r in rows if passes(*r)]
print('accepting combos (s1,lab,expert):', ok)
no_lab = [r for r in ok if not r[1]]
print('accepted WITHOUT any lab confirmation:', no_lab)
assert (True, False, True) in ok

# S1 has no defined observable/target, so a trivial script satisfies it.
def trivial_screen():
    return True  # 'reproducible' (deterministic), 'analytical' (none), no claim tested
print('trivial in-silico screen passes S1:', trivial_screen())
assert trivial_screen()

# Lab stage is not defined for a qualitative strategic-management / social-enterprise case study
print('tier3_hybrid_lab applied to domain:', SPEC['domain'], '-> no wet-lab observable exists; lab arm is dead, only unspecified expert review remains')

print()
print('=== 3. Unidentified review parameters: acceptance of GARBAGE ===')
# Panel size n, quorum q, per-reviewer leniency p are all unspecified.
def accept(n, q, p):
    return sum(math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(q, n + 1))

print('p(approve garbage per reviewer) | 3-of-3 | majority 2-of-3 | any 1-of-5')
lo, hi = 1.0, 0.0
for p in [0.1, 0.3, 0.5, 0.7, 0.9]:
    a, b, c = accept(3, 3, p), accept(3, 2, p), accept(5, 1, p)
    lo, hi = min(lo, a, b, c), max(hi, a, b, c)
    print('   %.1f                          | %.3f  | %.3f           | %.3f' % (p, a, b, c))
print('Garbage pass-rate range over spec-compatible panels: %.4f .. %.4f' % (lo, hi))
assert lo < 0.01 and hi > 0.95

print()
print('=== 4. Verifier is absent/self-reported ===')
v = SPEC['verification']
print('verifier_repo:', v['verifier_repo'], '| compute_runs_on:', v['compute_runs_on'])
assert 'pending' in v['verifier_repo']
print('RESULT: spec is satisfiable by a no-op screen + one unrubriced expert approval; outcome is set by unspecified reviewer parameters, not by problem content.')
