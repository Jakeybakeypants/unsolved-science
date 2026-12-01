import random
import math

# Criteria text for BIO-10088 (tier3_hybrid_lab / protocol_peer_review):
# 'reproducible in-silico / analytical screening followed by experimental
# lab confirmation or expert review.'
# The statement ('metabolic processes ... are unclear') names no observable,
# organism strain, threshold, or dataset, so the in-silico stage cannot be
# bound to the claim, and the lab stage is an OR with an unrubriced review.

CLAIMS = [
    'obligate_autotroph_H2_CO2',
    'obligate_heterotroph_peptides',
    'sulfate_reducer',
    'methanogen',
    'fermenter_of_sugars',
    'photoheterotroph',
]


def in_silico_screen(claim, seed=0):
    # Fixed-seed pseudo-screen: output is independent of the claim's content,
    # yet it is perfectly 'reproducible' (the only thing the criteria check).
    rng = random.Random(seed)
    scores = [rng.gauss(0.0, 1.0) for _ in range(1000)]
    return sum(scores) / len(scores), scores


def reproducible(claim):
    a, _ = in_silico_screen(claim, seed=0)
    b, _ = in_silico_screen(claim, seed=0)
    return a == b


def criteria_as_written(claim, lab_confirmed, expert_review):
    # stage 1 AND (stage 2a OR stage 2b); no rubric, no target, no threshold
    return reproducible(claim) and (lab_confirmed or expert_review)


accepted = [c for c in CLAIMS if criteria_as_written(c, lab_confirmed=False, expert_review=True)]
print('claims submitted:', len(CLAIMS))
print('accepted with NO lab work (expert_review=True only):', len(accepted))

pairs = [(a, b) for i, a in enumerate(CLAIMS) for b in CLAIMS[i + 1:]]
both = sum(1 for a, b in pairs if a in accepted and b in accepted)
print('mutually exclusive primary-metabolism claim pairs:', len(pairs))
print('pairs where BOTH contradictory claims pass:', both)

# Screen output is identical for every claim, so it carries zero information.
means = {c: in_silico_screen(c)[0] for c in CLAIMS}
spread = max(means.values()) - min(means.values())
print('screen mean spread across claims: %.3g' % spread)

assert len(accepted) == len(CLAIMS)
assert both == len(pairs)
assert math.isclose(spread, 0.0, abs_tol=1e-15)
print('PROOF: criteria accept every contradictory metabolic claim; the lab stage is optional via OR and the in-silico stage is claim-independent.')
