import math
import random

# Stdlib-only reproduction (no numpy/scipy needed).

SPEC = {
    "id": "SOC-20352",
    "title": "Tidying Up the Concept of Grand Challenges: A Bibliometric Analysis",
    "domain": "Social Sciences",
    "statement": "Peer-reviewed open frontier (2024, 13 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20352",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

print("=== PART 1: tier / verifier / problem mismatch ===")
v = SPEC["verification"]
is_bibliometric = "bibliometric" in SPEC["title"].lower()
needs_lab = "lab" in v["tier"] and "experimental lab confirmation" in v["criteria"]
verifier_pending = "pending" in v["verifier_repo"]
print("title is a bibliometric (literature-data) study:", is_bibliometric)
print("tier/criteria demand experimental lab stage:", needs_lab)
print("verifier repo is a 'pending' placeholder:", verifier_pending)
assert is_bibliometric and needs_lab and verifier_pending

required_params = ["database", "query", "date_window", "metric", "threshold", "expected_output"]
text_blob = (SPEC["statement"] + " " + v["criteria"]).lower()
present = [p for p in required_params if (p in v) or (p.replace("_", " ") in text_blob)]
print("identifying parameters of a bibliometric analysis specified: %d / %d" % (len(present), len(required_params)))
assert len(present) == 0

print()
print("=== PART 2: criteria-derived checker accepts contradictory vacuous payloads ===")


def criteria_checker(payload):
    # The only operational content of the criteria text: an 'in-silico/analytical' stage
    # and an 'expert review' (or lab) stage. Nothing about corpus, query or numeric target.
    stage1 = bool(payload.get("analytical_screening"))
    stage2 = bool(payload.get("expert_review")) or bool(payload.get("lab_confirmation"))
    return stage1 and stage2


payload_a = {"claim": "grand challenges form 3 distinct conceptual clusters", "analytical_screening": True, "expert_review": True}
payload_b = {"claim": "grand challenges form 11 distinct conceptual clusters", "analytical_screening": True, "expert_review": True}
payload_c = {"claim": "", "analytical_screening": True, "expert_review": True}
res = [criteria_checker(p) for p in (payload_a, payload_b, payload_c)]
print("3-cluster claim passes:", res[0])
print("11-cluster (contradictory) claim passes:", res[1])
print("empty claim passes:", res[2])
assert all(res)

print()
print("=== PART 3: unidentifiable 'tidy taxonomy' - cluster count is tunable at will ===")


def build_cooc(seed, n_papers=800, n_topics=6, kw_per_topic=8, kw_per_paper=4):
    rng = random.Random(seed)
    n_kw = n_topics * kw_per_topic
    cooc = [[0] * n_kw for _ in range(n_kw)]
    for _ in range(n_papers):
        t = rng.randrange(n_topics)
        kws = set()
        while len(kws) < kw_per_paper:
            if rng.random() < 0.7:
                kws.add(t * kw_per_topic + rng.randrange(kw_per_topic))
            else:
                kws.add(rng.randrange(n_kw))
        kws = sorted(kws)
        for i in range(len(kws)):
            for j in range(i + 1, len(kws)):
                cooc[kws[i]][kws[j]] += 1
                cooc[kws[j]][kws[i]] += 1
    return cooc


def n_clusters(cooc, thr, min_size=2):
    n = len(cooc)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(n):
        for j in range(i + 1, n):
            if cooc[i][j] >= thr:
                a, b = find(i), find(j)
                if a != b:
                    parent[a] = b
    sizes = {}
    for i in range(n):
        r = find(i)
        sizes[r] = sizes.get(r, 0) + 1
    return sum(1 for s in sizes.values() if s >= min_size)


cooc = build_cooc(seed=20352)
max_c = max(max(r) for r in cooc)
counts = {thr: n_clusters(cooc, thr) for thr in range(1, max_c + 2)}
distinct = sorted(set(counts.values()))
print("fixed corpus (seed 20352); threshold -> #clusters (min size 2):")
print(" ".join("%d:%d" % (t, c) for t, c in counts.items()))
print("distinct cluster counts reachable by only changing threshold:", distinct)
assert len(distinct) >= 3

# Same threshold, different corpus draws (same generative process): cluster count not stable.
for thr in (9, 11, 13):
    per_seed = [n_clusters(build_cooc(s), thr) for s in range(1, 9)]
    print("threshold %d across 8 corpus draws: %s (range %d)" % (thr, per_seed, max(per_seed) - min(per_seed)))

# Gaming: choose threshold so output equals any pre-chosen 'finding'
target = distinct[len(distinct) // 2]
thr_star = min(t for t, c in counts.items() if c == target)
print("gaming demo: to 'confirm' a taxonomy with %d clusters, just set threshold=%d (no principled justification needed)" % (target, thr_star))

print()
print("CONCLUSION: tier3_hybrid_lab requires a physical lab stage that cannot exist for a bibliometric study; the verifier is a pending")
print("placeholder; and with no corpus/query/metric/threshold fixed, contradictory conclusions all pass and the output is tunable.")
