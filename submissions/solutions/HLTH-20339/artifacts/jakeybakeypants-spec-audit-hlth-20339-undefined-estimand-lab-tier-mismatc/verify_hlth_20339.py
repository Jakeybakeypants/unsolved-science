import math
import random

# Spec of HLTH-20339 as shipped in the catalog (relevant fields only)
SPEC = {
    "title": "Three-year dynamics and unsolved problems of lipid-lowering therapy",
    "statement": "Peer-reviewed open frontier (2015, 3 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/hlth-20339",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

# ---- Part 1: static audit of the spec text -------------------------------
crit = SPEC["criteria"].lower()
stmt = SPEC["statement"].lower()
checks = {
    "criteria offers 'or' escape (lab confirmation OR expert review)": " or " in crit,
    "no numeric threshold/endpoint in criteria": not any(ch.isdigit() for ch in crit),
    "statement names no estimand (LDL-C, MACE, target attainment, adherence)": not any(k in stmt for k in ("ldl", "mace", "adherence", "statin", "target")),
    "verifier is a pending stub": "pending" in SPEC["verifier_repo"],
    "lab tier assigned to a clinical-cohort lipid-therapy topic": SPEC["tier"] == "tier3_hybrid_lab" and "lipid" in SPEC["title"].lower(),
}
print("== Static spec checks ==")
for k, v in checks.items():
    print(f"  [{'FLAG' if v else 'ok  '}] {k}")
assert all(checks.values())

# ---- Part 2: forking-paths demo -------------------------------------------
# Because the 'in-silico / analytical screening' stage has no pre-specified
# estimand, any endpoint x timepoint x subgroup can be reported as 'the' result.
# Simulate a 3-year lipid-lowering cohort where the 'intervention' arm has
# EXACTLY ZERO true effect, then pick the best-looking analysis.

N_ENDPOINTS = 9   # LDL-C at 12/24/36 mo, LDL<2.5 at 3 times, LDL<1.8 at 3 times
N_STRATA = 7      # all, sex(2), diabetes(2), age>=65(2)


def run_study(rng, n_per_arm):
    cnt = [[0, 0] for _ in range(N_STRATA)]
    S = [[[0.0] * N_ENDPOINTS for _ in range(2)] for _ in range(N_STRATA)]
    Q = [[[0.0] * N_ENDPOINTS for _ in range(2)] for _ in range(N_STRATA)]
    for i in range(2 * n_per_arm):
        arm = i % 2
        a0 = rng.random() < 0.5
        a1 = rng.random() < 0.5
        a2 = rng.random() < 0.5
        u = rng.gauss(0, 1)
        l = [2.2 + 0.6 * u + 0.4 * rng.gauss(0, 1) for _ in range(3)]
        ys = l + [1.0 if x < 2.5 else 0.0 for x in l] + [1.0 if x < 1.8 else 0.0 for x in l]
        strata = (0, 1 + int(a0), 3 + int(a1), 5 + int(a2))
        for s in strata:
            cnt[s][arm] += 1
            Ss = S[s][arm]
            Qs = Q[s][arm]
            for e in range(N_ENDPOINTS):
                y = ys[e]
                Ss[e] += y
                Qs[e] += y * y
    ps, ds = [], []
    for s in range(N_STRATA):
        n0, n1 = cnt[s]
        for e in range(N_ENDPOINTS):
            if n0 < 3 or n1 < 3:
                ps.append(1.0); ds.append(0.0); continue
            m0 = S[s][0][e] / n0
            m1 = S[s][1][e] / n1
            v0 = max((Q[s][0][e] - S[s][0][e] ** 2 / n0) / (n0 - 1), 0.0)
            v1 = max((Q[s][1][e] - S[s][1][e] ** 2 / n1) / (n1 - 1), 0.0)
            se = math.sqrt(v0 / n0 + v1 / n1)
            if se == 0:
                ps.append(1.0); ds.append(0.0); continue
            z = (m1 - m0) / se
            ps.append(math.erfc(abs(z) / math.sqrt(2)))
            ds.append(m1 - m0)
    return ps, ds


rng = random.Random(20339)
SIMS = 100
N_ARM = 150
studies = [run_study(rng, N_ARM) for _ in range(SIMS)]
K = len(studies[0][0])

prespec_hits = sum(1 for ps, _ in studies if ps[0] < 0.05)
fork_hits = sum(1 for ps, _ in studies if min(ps) < 0.05)
bonf_hits = sum(1 for ps, _ in studies if min(ps) < 0.05 / K)

# Does the cherry-picked 'winner' replicate in an independent null cohort?
rep = 0
for i in range(SIMS):
    ps, ds = studies[i]
    j = min(range(K), key=lambda k: ps[k])
    ps2, ds2 = studies[(i + 1) % SIMS]
    if ps2[j] < 0.05 and ds2[j] * ds[j] > 0:
        rep += 1

print()
print("== Forking-paths demo (true effect = 0 in every simulated study) ==")
print(f"  analyses available to the submitter per study : {K}")
print(f"  single pre-specified analysis 'significant'   : {prespec_hits}/{SIMS} = {prespec_hits/SIMS:.2f}")
print(f"  best-of-{K} analysis 'significant' (p<0.05)    : {fork_hits}/{SIMS} = {fork_hits/SIMS:.2f}")
print(f"  best-of-{K} surviving Bonferroni (p<{0.05/K:.5f}) : {bonf_hits}/{SIMS} = {bonf_hits/SIMS:.2f}")
print(f"  cherry-picked winner replicates in fresh cohort: {rep}/{SIMS} = {rep/SIMS:.2f}")

assert fork_hits / SIMS > 0.5, "forking-path exploit did not materialize"
assert rep / SIMS < 0.15, "winner unexpectedly replicates"
print()
print("RESULT: criteria define no estimand, endpoint, multiplicity control or independent-replication rule, "
      "so a null effect can be presented as a 'reproducible screening hit' (>50% of null studies) that "
      "does not replicate (~5%). The 'or expert review' branch also removes the lab stage entirely.")
