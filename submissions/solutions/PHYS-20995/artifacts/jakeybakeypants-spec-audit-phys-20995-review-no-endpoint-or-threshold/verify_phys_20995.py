import random
import json

SPEC = json.loads('''{
 "id": "PHYS-20995",
 "title": "Nanoparticles and nanomaterials as inevitable modern toxic agents. Review. Part 3. Influence of nanoparticles on brain and behavior. Conclusions and unsolved problems",
 "field": "Materials Science",
 "subfield": "Nanomaterials & Nanotechnology",
 "statement": "Peer-reviewed open frontier (2022, 0 citations) in Materials Science > Nanomaterials & Nanotechnology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
 "verification": {
  "tier": "tier3_hybrid_lab",
  "adapter": "protocol_peer_review",
  "verifier_repo": "verifiers/pending/phys-20995",
  "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
  "compute_runs_on": "contributor_local"
 }
}''')

print('=== A. Identifiability: which measurable ingredients does the spec define? ===')
text = (SPEC['statement'] + ' ' + SPEC['verification']['criteria']).lower()
required = {
    'nanoparticle composition (e.g. TiO2, Ag, CNT)': ['tio2', 'silver', 'carbon nanotube', 'fullerene', 'zno'],
    'particle size / dose': [' nm', 'mg/kg', 'dose', 'size'],
    'species / model system': ['mouse', 'mice', 'rat', 'zebrafish', 'human cohort', 'in vitro'],
    'behavioral or neuro endpoint': ['memory', 'anxiety', 'locomotor', 'dopamine', 'neuro'],
    'numeric pass/fail threshold': ['p <', 'p<', 'effect size', 'threshold', 'confidence', '%'],
    'named unsolved question': ['whether', 'determine', 'quantify', 'predict'],
}
missing = 0
for name, kws in required.items():
    present = any(k in text for k in kws)
    missing += (not present)
    print('  %-48s present=%s' % (name, present))
print('  -> %d of %d required ingredients are absent' % (missing, len(required)))
assert missing == len(required)

print()
print('=== B. Literal implementation of the criteria accepts anything ===')

def stage1_reproducible(screen_fn):
    # 'reproducible in-silico / analytical screening': same output on two runs. No target value is specified.
    return screen_fn() == screen_fn()

def stage2(payload):
    # 'experimental lab confirmation OR expert review' : logical OR, with no identity or evidence requirement
    return bool(payload.get('lab_confirmation')) or bool(payload.get('expert_review'))

def literal_verifier(payload):
    return stage1_reproducible(payload['screen']) and stage2(payload)

def make_screen(seed, effect):
    def f():
        r = random.Random(seed)
        return round(effect + r.gauss(0, 1), 6)
    return f

payloads = {
    'claim A: NPs IMPAIR memory (effect=-2.0)': {'screen': make_screen(1, -2.0), 'expert_review': 'self-asserted'},
    'claim B: NPs ENHANCE memory (effect=+2.0)': {'screen': make_screen(1, 2.0), 'expert_review': 'self-asserted'},
    'claim C: NO effect at all (effect=0.0)': {'screen': make_screen(1, 0.0), 'expert_review': 'self-asserted'},
    'claim D: constant screen returning 42': {'screen': (lambda: 42), 'expert_review': True},
}
accepted = 0
for k, p in payloads.items():
    ok = literal_verifier(p)
    accepted += ok
    print('  %-45s accepted=%s' % (k, ok))
print('  -> %d of %d mutually contradictory or null claims pass' % (accepted, len(payloads)))
assert accepted == len(payloads)

rej = literal_verifier({'screen': make_screen(1, 2.0)})
print('  same screen with no lab/expert field accepted=%s (only the free-form OR clause matters)' % rej)
assert rej is False

print()
print('=== C. Fixed-seed overfitting: pass rate vs. effect size ===')
rates = []
for eff in [-5, -1, 0, 1, 5]:
    n = 1000
    ok = sum(literal_verifier({'screen': make_screen(s, eff), 'expert_review': 'x'}) for s in range(n))
    rates.append(ok / n)
    print('  true effect=%+d  pass rate=%.3f' % (eff, ok / n))
assert all(r == 1.0 for r in rates)
print('  -> pass rate is 1.000 for every effect size: the verdict is independent of the science')

print()
print('=== D. Tier / adapter / compute mismatch ===')
v = SPEC['verification']
print('  tier=%s requires wet-lab evidence, but compute_runs_on=%s' % (v['tier'], v['compute_runs_on']))
print('  verifier_repo=%s (pending: no executable verifier exists)' % v['verifier_repo'])
print('  adapter=%s is human review: no machine-checkable schema' % v['adapter'])
assert 'pending' in v['verifier_repo'] and v['compute_runs_on'] == 'contributor_local'

print()
print('=== E. Domain/field mismatch ===')
title = SPEC['title'].lower()
tox = sum(title.count(w) for w in ['toxic', 'brain', 'behavior'])
mat = sum(title.count(w) for w in ['synthesis', 'lattice', 'alloy', 'band gap', 'crystal'])
print('  title toxicology/neuro keyword hits=%d, materials-synthesis keyword hits=%d, field=%s' % (tox, mat, SPEC['field']))
assert tox >= 3 and mat == 0

print()
print('RESULT: PHYS-20995 has no concrete claim, endpoint or threshold; the OR-gated criteria accept contradictory and null submissions.')
