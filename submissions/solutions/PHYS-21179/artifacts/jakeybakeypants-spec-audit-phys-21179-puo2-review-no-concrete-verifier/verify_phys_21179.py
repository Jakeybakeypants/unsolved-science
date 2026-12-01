import math

spec = {
    'title': 'Synthesis and multi-scale properties of PuO 2 nanoparticles: recent advances and open questions',
    'statement': 'Peer-reviewed open frontier (2022, 32 citations) in Materials Science > Materials Characterization & Analysis. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-21179',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== Part 1: static audit of the spec text ===')
crit = spec['criteria'].lower()
stmt = spec['statement']
required_terms = ['threshold', 'tolerance', 'metric', 'dataset', 'seed', 'units', 'nm', 'angstrom', 'error']
missing = [t for t in required_terms if t not in crit]
has_digit = any(ch.isdigit() for ch in spec['criteria'])
print('criteria contains any number:', has_digit)
print('missing quantitative/identifiability terms:', missing)
print('statement names PuO2 / any observable:', ('puo' in stmt.lower()), ('size' in stmt.lower()))
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])
assert not has_digit and len(missing) == len(required_terms)
assert 'puo' not in stmt.lower()
assert 'pending' in spec['verifier_repo']

print()
print('=== Part 2: logical ambiguity of the gate ("lab confirmation OR expert review") ===')

def gate_literal(stage1_ok, lab, expert):
    return stage1_ok and (lab or expert)

def gate_tier3_intent(stage1_ok, lab, expert):
    # tier3_hybrid_lab implies a real lab stage
    return stage1_ok and lab

disagree = []
for s in (False, True):
    for l in (False, True):
        for e in (False, True):
            a = gate_literal(s, l, e)
            b = gate_tier3_intent(s, l, e)
            if a != b:
                disagree.append((s, l, e, a, b))
print('input combos (stage1, lab, expert) where literal reading != tier3 intent:', disagree)
assert (True, False, True, True, False) in disagree
print('=> a submission with NO lab data and only an expert thumbs-up passes the literal criteria,')
print('   even though the tier is labelled tier3_hybrid_lab. Stage 1 has no defined pass condition at all.')

print()
print('=== Part 3: unidentified observable ("nanoparticle size" / multi-scale properties) ===')
lam = 1.5406          # Cu K-alpha, Angstrom
a_lat = 5.396         # PuO2 fluorite lattice parameter, Angstrom
d111 = a_lat / math.sqrt(3.0)
theta = math.asin(lam / (2.0 * d111))
two_theta = math.degrees(2.0 * theta)
print('PuO2 (111): d = %.4f A, 2theta = %.3f deg' % (d111, two_theta))

def scherrer_nm(K, fwhm_deg):
    beta = math.radians(fwhm_deg)
    return K * lam / (beta * math.cos(theta)) / 10.0

observed = 1.50   # deg, hypothetical broad nanocrystalline peak
instr = 0.10      # deg, hypothetical instrument width
corrected = math.sqrt(observed ** 2 - instr ** 2)
sizes = {}
for K in (0.89, 0.94):
    sizes['K=%.2f raw' % K] = scherrer_nm(K, observed)
    sizes['K=%.2f instr-corrected' % K] = scherrer_nm(K, corrected)
for k, v in sizes.items():
    print('Scherrer crystallite size, %-24s %.3f nm' % (k, v))
spread_scherrer = max(sizes.values()) / min(sizes.values())
print('spread from convention choices alone (same pattern): x%.3f' % spread_scherrer)

# Illustrative values for other legitimately-called "particle size" observables of the SAME sample
claims = {
    'XRD crystallite (Scherrer)': min(sizes.values()),
    'TEM primary particle (illustrative)': 5.0,
    'DLS hydrodynamic aggregate (illustrative)': 60.0,
}
for k, v in claims.items():
    print('%-45s %.2f nm' % (k, v))
spread_all = max(claims.values()) / min(claims.values())
print('max/min across observables all valid as "nanoparticle size": x%.1f' % spread_all)
assert spread_all > 10
assert spread_scherrer > 1.05

print()
print('RESULT: the spec names no observable, tolerance, dataset, or Stage-1 pass rule; the gate is')
print('satisfiable with expert review only; and conflated size observables differ by >10x.')
print('LOOPHOLE CONFIRMED')
