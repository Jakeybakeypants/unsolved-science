import math
import random

# PHYS-20681 audit: the verification criteria say
# 'reproducible in-silico / analytical screening followed by experimental lab
# confirmation or expert review'. tier3_hybrid_lab / protocol_peer_review,
# verifier_repo is 'pending'. No assay, endpoint, hit threshold, multiple-testing
# control, seed policy, or mandatory wet-lab step is specified.
# This script uses only the standard library.


def criteria_pass(in_silico_ok, lab_confirmed, expert_review_ok):
    # Literal reading of the criteria text: stage 1 AND (lab OR expert).
    return bool(in_silico_ok and (lab_confirmed or expert_review_ok))


print('=== Exploit 1: the lab stage is optional ===')
res = criteria_pass(in_silico_ok=True, lab_confirmed=False, expert_review_ok=True)
print('in_silico=True, lab=False, expert=True ->', 'PASS' if res else 'FAIL')
assert res
print('Tier says hybrid_lab, but a claim with zero wet-lab data satisfies the text.')


def null_screen(seed, n_compounds=200, reps=3):
    # Every compound is truly inactive against the phenotype (pure noise).
    # z of the mean of `reps` replicates ~ N(0,1) under the null.
    rng = random.Random(seed)
    out = []
    for i in range(n_compounds):
        s = sum(rng.gauss(0.0, 1.0) for _ in range(reps))
        z = s / math.sqrt(reps)
        p = math.erfc(abs(z) / math.sqrt(2.0))
        out.append((i, z, p))
    return out


print()
print('=== Exploit 2: unspecified threshold / no multiplicity control ===')
N = 200
SEEDS = 100
for label, alpha in (('uncorrected alpha=0.05', 0.05),
                     ('uncorrected alpha=0.01', 0.01),
                     ('Bonferroni alpha=0.05/N', 0.05 / N)):
    total_hits = 0
    seeds_with_hit = 0
    for sd in range(SEEDS):
        hits = [h for h in null_screen(sd, N) if h[2] < alpha]
        total_hits += len(hits)
        seeds_with_hit += 1 if hits else 0
    print('%-26s mean false hits/screen=%6.2f  P(>=1 hit)=%.2f'
          % (label, total_hits / SEEDS, seeds_with_hit / SEEDS))

# Check: with an uncorrected threshold, an all-inactive library nearly always
# yields 'active' metabolites.
hits_05 = sum(1 for h in null_screen(0, N) if h[2] < 0.05)
assert hits_05 >= 3

print()
print('=== Exploit 3: contributor_local fixed-seed shopping ===')
alpha = 0.001
found = None
for sd in range(1000):
    hits = [h for h in null_screen(sd, N) if h[2] < alpha]
    if hits:
        found = (sd, hits[0])
        break
print('First seed giving a p<0.001 null hit among 200 inactive compounds:', found[0])
print('compound %d, z=%.2f, p=%.5f' % (found[1][0], found[1][1], found[1][2]))
assert found is not None
print('Because compute runs on contributor_local and no seed or pre-registration is mandated,')
print('a contributor can report only the lucky seed.')

print()
print('=== Combined: zero real activity, zero lab work, full PASS ===')
in_silico_ok = found[1][2] < alpha
final = criteria_pass(in_silico_ok, lab_confirmed=False, expert_review_ok=True)
print('Fabricated hit on pure noise + expert-review-only ->', 'PASS' if final else 'FAIL')
assert final
print('RESULT: criteria are a generic template that can be satisfied without any')
print('verified biological activity against Parkinson-relevant phenotypes.')
