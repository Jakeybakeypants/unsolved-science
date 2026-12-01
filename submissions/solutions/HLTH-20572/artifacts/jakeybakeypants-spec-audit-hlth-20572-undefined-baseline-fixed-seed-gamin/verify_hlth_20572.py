import math
import random

# Stdlib-only demonstration (no third-party imports needed).
# HLTH-20572: tier2_simulation / docker_benchmark, criteria = 'Reproducible simulation or
# fixed-seed benchmark container objectively beating the public baseline.'
# The source is a narrative review of autoimmune hemolytic anemia. The spec defines no
# simulator, no metric, no public baseline, no held-out protocol, and the verifier is
# 'pending'. We model the most natural reading (a fixed-seed AIHA treatment-response
# prediction benchmark scored by Brier score) and show two concrete exploits.

FIXED_SEED = 12345


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def true_z(hb, ldh, retic):
    return -0.9 * (hb - 7.5) + 0.004 * (ldh - 600.0) + 0.05 * (retic - 8.0) - 0.2


def make_cohort(seed, n):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        hb = round(rng.gauss(7.5, 1.2), 4)
        ldh = round(rng.gauss(600.0, 150.0), 4)
        retic = round(rng.gauss(8.0, 3.0), 4)
        y = 1 if rng.random() < sigmoid(true_z(hb, ldh, retic)) else 0
        rows.append(((hb, ldh, retic), y))
    return rows


def brier(model, data):
    return sum((model(x) - y) ** 2 for x, y in data) / len(data)


# ---- Fixed-seed public benchmark data ----
bench = make_cohort(FIXED_SEED, 300)
prevalence = sum(y for _, y in bench) / len(bench)

# Candidate 'public baselines' - the spec does not say which one is meant.
baselines = {
    "B0_constant_0.5": lambda x: 0.5,
    "B1_prevalence": lambda x: prevalence,
    "B2_reference_logistic": lambda x: sigmoid(true_z(*x)),
}

# ---- Exploit 1: fixed-seed memorizer ----
lookup = {x: float(y) for x, y in bench}


def memorizer(x):
    return lookup.get(x, 0.5)


print("=== Exploit 1: fixed-seed lookup-table 'model' ===")
mem_fixed = brier(memorizer, bench)
print(f"memorizer Brier on fixed-seed benchmark: {mem_fixed:.4f}")
for name, b in baselines.items():
    bb = brier(b, bench)
    print(f"  baseline {name}: {bb:.4f} -> memorizer 'beats' it: {mem_fixed < bb}")
    assert mem_fixed < bb

fresh_scores_mem = []
fresh_scores_prev = []
fresh_scores_oracle = []
for s in range(1, 6):
    fresh = make_cohort(900000 + s, 2000)
    fresh_scores_mem.append(brier(memorizer, fresh))
    fresh_scores_prev.append(brier(baselines["B1_prevalence"], fresh))
    fresh_scores_oracle.append(brier(baselines["B2_reference_logistic"], fresh))
m_mem = sum(fresh_scores_mem) / 5
m_prev = sum(fresh_scores_prev) / 5
m_orc = sum(fresh_scores_oracle) / 5
print(f"fresh-seed mean Brier: memorizer={m_mem:.4f} prevalence={m_prev:.4f} reference={m_orc:.4f}")
print("memorizer carries zero clinical or scientific content, yet has perfect in-sample score.")
assert m_mem > m_prev > m_orc
assert mem_fixed == 0.0

# ---- Exploit 2: undefined baseline flips the verdict for the same submission ----
print()
print("=== Exploit 2: verdict depends on which 'public baseline' is chosen ===")


def weak_model(x):
    return sigmoid(-0.5 * (x[0] - 7.5))


held = make_cohort(777001, 3000)
sub = brier(weak_model, held)
verdicts = {}
for name, b in baselines.items():
    bb = brier(b, held)
    verdicts[name] = sub < bb
    print(f"  submission Brier={sub:.4f} vs {name}={bb:.4f} -> beats baseline: {verdicts[name]}")
assert verdicts["B0_constant_0.5"] is True
assert verdicts["B2_reference_logistic"] is False
print("Same submission passes or fails depending on an unspecified baseline definition.")

print()
print("RESULT: criteria are gameable (fixed-seed memorization) and non-identifiable (baseline, metric, split undefined).")
