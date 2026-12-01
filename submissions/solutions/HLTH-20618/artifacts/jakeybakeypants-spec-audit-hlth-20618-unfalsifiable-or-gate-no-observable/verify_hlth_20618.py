import math
import random
import itertools

# Stdlib-only reproduction (no numpy needed).
# Audit of HLTH-20618: tier3_hybrid_lab / protocol_peer_review.
# Criteria text: 'Two-stage validation: reproducible in-silico / analytical screening
# followed by experimental lab confirmation OR expert review.'


def spec_verdict(stage1_reproducible, lab_confirmed, expert_review):
    # Literal encoding of the criteria: stage1 AND (lab OR expert).
    return stage1_reproducible and (lab_confirmed or expert_review)


print('=== Part 1: the OR gate makes the wet-lab stage optional ===')
lab_free_passes = []
for s1, lab, exp in itertools.product([False, True], repeat=3):
    v = spec_verdict(s1, lab, exp)
    print(f'stage1={s1!s:5} lab={lab!s:5} expert={exp!s:5} -> pass={v}')
    if v and not lab:
        lab_free_passes.append((s1, lab, exp))
print('Passing combinations with NO experimental lab confirmation:', lab_free_passes)
assert lab_free_passes, 'expected a lab-free pass'
print('=> tier3_hybrid_lab can be satisfied with zero wet-lab data.\n')


print('=== Part 2: no defined observable/threshold -> null data can pass stage 1 ===')
print('The spec never says whether the target is surface CD62P, soluble sP-selectin,')
print('platelet-monocyte aggregate (PMA) %, PMA on a monocyte subset, a cytokine, etc.')
print('Any one of K observables can be reported. Simulate pure NULL data (no effect).')

rng = random.Random(20618)
n = 20           # per-group sample size
trials = 20000
alpha = 0.05
sd_mean = 1.0 / math.sqrt(n)
se_diff = math.sqrt(2.0 / n)


def p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


results = {}
for K in (1, 3, 6, 20):
    hits = 0
    for _ in range(trials):
        best_p = 1.0
        for _k in range(K):
            m1 = rng.gauss(0.0, sd_mean)
            m2 = rng.gauss(0.0, sd_mean)
            z = (m1 - m2) / se_diff
            p = p_two_sided(z)
            if p < best_p:
                best_p = p
        if best_p < alpha:
            hits += 1
    emp = hits / trials
    theo = 1 - (1 - alpha) ** K
    results[K] = (emp, theo)
    print(f'K={K:2d} observables: empirical P(at least one p<0.05 | no effect)={emp:.4f}  theory={theo:.4f}')

assert abs(results[6][0] - results[6][1]) < 0.02
assert results[20][0] > 0.6
print('=> with 6 candidate readouts ~26% of null studies yield a "significant" finding; with 20, ~64%.\n')


print('=== Part 3: "reproducible" check satisfied by a fixed-seed noise result ===')


def fake_in_silico_screen(seed):
    r = random.Random(seed)
    # Cherry-pick the best of 20 random readouts and call it the finding.
    best = max(abs(r.gauss(0, 1)) for _ in range(20))
    return round(best, 12)


run_a = fake_in_silico_screen(7)
run_b = fake_in_silico_screen(7)
reproducible = (run_a == run_b)
print('run A =', run_a, ' run B =', run_b, ' bit-identical reproducible =', reproducible)
assert reproducible
verdict = spec_verdict(reproducible, lab_confirmed=False, expert_review=True)
print('Final verdict for a noise-derived claim with a single expert sign-off and no lab data:', verdict)
assert verdict is True
print('\nCONCLUSION: the criteria are non-falsifiable and gameable: OR gate removes the lab stage,')
print('no observable/effect-size/alpha/multiplicity control is specified, and reproducibility is')
print('satisfiable by fixed-seed noise. Verifier repo is also only a pending placeholder.')
