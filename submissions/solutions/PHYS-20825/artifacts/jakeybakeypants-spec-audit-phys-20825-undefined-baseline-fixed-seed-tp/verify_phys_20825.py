import math
import random

# PHYS-20825 audit: the criteria say 'Reproducible simulation or fixed-seed benchmark
# container objectively beating the public baseline'. The catalog entry names no
# baseline, dataset, metric, held-out split, or seed policy. The source paper
# (proactive assessment of transformation products, TPs, in the water cycle) is a
# review/strategy paper with no single numeric target. This script builds a toy
# TP-toxicity benchmark and shows two concrete exploits that the spec permits.
# Pure stdlib, so it runs without numpy.


def gen(seed, n=600):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        logkow = round(rng.gauss(3.0, 1.5), 6)
        mw = round(rng.gauss(300.0, 80.0), 6)
        score = 0.8 * (logkow - 3.0) + 0.004 * (mw - 300.0) + rng.gauss(0.0, 0.5)
        rows.append(((logkow, mw), score > 1.0))
    return rows


def baseline(x):
    # 'public baseline': simple QSAR-like threshold rule
    return 0.8 * (x[0] - 3.0) + 0.004 * (x[1] - 300.0) > 1.0


def always_toxic(x):
    return True


def metrics(pred, rows):
    tp = fp = tn = fn = 0
    for x, y in rows:
        p = pred(x)
        if p and y:
            tp += 1
        elif p and not y:
            fp += 1
        elif (not p) and y:
            fn += 1
        else:
            tn += 1
    acc = (tp + tn) / len(rows)
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    return acc, rec


FIXED_SEED = 0
bench = gen(FIXED_SEED)

# Exploit 1: the fixed seed is public, so a submission can embed the answer table
# for exactly that seed. It does no science and still 'objectively beats' baseline.
table = {x: y for x, y in bench}


def memorizer(x):
    return table.get(x, False)


b_acc, b_rec = metrics(baseline, bench)
m_acc, m_rec = metrics(memorizer, bench)
print("== Exploit 1: fixed-seed memorisation ==")
print(f"fixed seed {FIXED_SEED}: baseline acc={b_acc:.3f}  memorizer acc={m_acc:.3f}")

fresh_b = []
fresh_m = []
for s in range(1, 21):
    d = gen(s)
    fresh_b.append(metrics(baseline, d)[0])
    fresh_m.append(metrics(memorizer, d)[0])
fb = sum(fresh_b) / len(fresh_b)
fm = sum(fresh_m) / len(fresh_m)
print(f"20 fresh seeds: baseline mean acc={fb:.3f}  memorizer mean acc={fm:.3f}")
assert m_acc == 1.0 and m_acc > b_acc
assert fm < fb
print("Memorizer 'beats' the baseline on the fixed seed (perfect score) but loses on fresh data.")

# Exploit 2: 'beating the baseline' is metric-dependent; the spec names no metric.
bench2 = gen(123)
ba, br = metrics(baseline, bench2)
aa, ar = metrics(always_toxic, bench2)
print("\n== Exploit 2: metric ambiguity ==")
print(f"baseline      acc={ba:.3f} recall={br:.3f}")
print(f"always_toxic  acc={aa:.3f} recall={ar:.3f}")
assert ba > aa      # baseline wins on accuracy
assert ar > br      # trivial predictor wins on recall
print("Ranking flips with the metric: a trivial 'flag everything' predictor beats the")
print("baseline on recall (a plausible proactive-hazard metric) and loses on accuracy.")

print("\nCONCLUSION: with no specified baseline, metric, held-out seeds or data provenance,")
print("the tier2 docker_benchmark criterion is gameable by seed memorisation and metric choice.")
