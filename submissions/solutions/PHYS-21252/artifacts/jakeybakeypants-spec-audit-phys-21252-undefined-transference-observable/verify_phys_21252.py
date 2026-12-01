import math
import random

# PHYS-21252 spec audit: stdlib only (no numpy needed).
# The catalog entry wraps a review paper (J. Phys. Chem. Lett. 2025, dynamical ion
# correlations in polymer/membrane electrolytes). It names no observable, no
# threshold, no dataset and no tolerance. The tier3_hybrid_lab / protocol_peer_review
# criteria are also satisfiable with the lab stage skipped.

spec = {
    "title": "Dynamical Ion Correlations in Polymer and Membrane Electrolytes: Recent Advances and Open Questions",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/phys-21252",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

print("=== Part 1: the criteria text pins down nothing quantitative ===")
crit = spec["criteria"]
n_digits = sum(ch.isdigit() for ch in crit)
has_or = " or " in crit
print("digits in criteria:", n_digits)
print("contains disjunctive 'or' between lab confirmation and expert review:", has_or)
print("verifier_repo is a pending placeholder:", "pending" in spec["verifier_repo"])


def passes(in_silico_ok, lab_ok, expert_ok):
    # literal reading of the criteria text
    return in_silico_ok and (lab_ok or expert_ok)


print("pass with NO lab data, just in-silico + one expert:", passes(True, False, True))
assert n_digits == 0 and has_or and passes(True, False, True)


print()
print("=== Part 2: 'ion correlation' observables are not interchangeable ===")
# Onsager coefficients L_ij = L_i^self * delta_ij + L_ij^distinct (solvent/polymer-fixed frame)
#   Nernst-Einstein (uncorrelated) transference: t_NE = Ls+ / (Ls+ + Ls-)
#   True transference with correlations: t_true = (L++ - L+-) / (L++ + L-- - 2 L+-)
#   Conductivity sigma ~ L++ + L-- - 2 L+-; ionicity = sigma / (Ls+ + Ls-)


def metrics(sp, sm, dpp, dmm, dpm):
    lpp = sp + dpp
    lmm = sm + dmm
    det = lpp * lmm - dpm * dpm
    psd = (lpp > 0) and (lmm > 0) and (det >= 0)
    sigma = lpp + lmm - 2 * dpm
    t_ne = sp / (sp + sm)
    t_true = (lpp - dpm) / sigma if sigma > 0 else float('nan')
    ionicity = sigma / (sp + sm)
    return psd, t_ne, t_true, sigma, ionicity


A = metrics(0.30, 0.70, 0.05, 0.05, 0.20)
B = metrics(0.20, 0.80, 0.00, 0.00, -0.05)
for name, m in (("A", A), ("B", B)):
    print("electrolyte %s: physical(PSD)=%s t_NE=%.4f t_true=%.4f sigma=%.3f ionicity=%.3f" % (name, m[0], m[1], m[2], m[3], m[4]))
assert A[0] and B[0]
assert A[1] > B[1]      # A wins on the uncorrelated (NMR / Nernst-Einstein) metric
assert A[2] < B[2]      # B wins on the true correlated transference number
print("RANKING FLIP: A beats B under t_NE (%.3f > %.3f) but loses under t_true (%.3f < %.3f)" % (A[1], B[1], A[2], B[2]))
thr = 0.25
print("threshold t > %.2f: A passes under t_NE=%s, under t_true=%s" % (thr, A[1] > thr, A[2] > thr))
assert (A[1] > thr) and not (A[2] > thr)


print()
print("=== Part 3: the flip is generic, not a corner case ===")
rng = random.Random(12345)
samples = []
while len(samples) < 200:
    sp = rng.uniform(0.05, 1.0)
    sm = rng.uniform(0.05, 1.0)
    dpp = rng.uniform(-0.04, 0.3)
    dmm = rng.uniform(-0.04, 0.3)
    dpm = rng.uniform(-0.3, 0.3)
    m = metrics(sp, sm, dpp, dmm, dpm)
    if m[0] and m[3] > 0:
        samples.append(m)

disc = 0
total = 0
for i in range(len(samples)):
    for j in range(i + 1, len(samples)):
        total += 1
        d_ne = samples[i][1] - samples[j][1]
        d_tr = samples[i][2] - samples[j][2]
        if d_ne * d_tr < 0:
            disc += 1
frac = disc / total
print("random physical electrolytes: %d, pairs: %d" % (len(samples), total))
print("pairs ranked oppositely by t_NE and t_true: %d (%.1f%%)" % (disc, 100 * frac))
thr_dis = sum(1 for m in samples if (m[1] > 0.4) != (m[2] > 0.4))
print("electrolytes whose pass/fail at t>0.4 depends on the chosen definition: %d of %d (%.1f%%)" % (thr_dis, len(samples), 100.0 * thr_dis / len(samples)))
assert frac > 0.05
assert thr_dis > 0
print()
print("CONCLUSION: without a pinned observable, frame, concentration/temperature, dataset and tolerance, an 'in-silico screening' claim can be made to pass or fail by choosing the definition, and the lab stage is optional.")
