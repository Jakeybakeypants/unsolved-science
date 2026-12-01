import random
import statistics

# Stdlib-only demonstration of two gaming vectors in HLTH-20607's verification spec:
# 'Reproducible simulation or fixed-seed benchmark container objectively beating
# the public baseline.' The spec defines no simulator, metric, baseline, seed
# policy or held-out set. The source is a legal/regulatory paper on telemedicine.

FIXED_SEED = 12345
N = 200


def gen(seed, n=N):
    r = random.Random(seed)
    s = [r.random() for _ in range(n)]
    need = [1 if s[i] + r.gauss(0, 0.15) > 0.6 else 0 for i in range(n)]
    return s, need


def cost_asym(dec, need, c_miss=10, c_unn=1):
    c = 0
    for d, y in zip(dec, need):
        if y == 1 and d == 0:
            c += c_miss
        elif y == 0 and d == 1:
            c += c_unn
    return c


def baseline(s):
    return [1 if x > 0.6 else 0 for x in s]


# ---- Exploit 1: fixed-seed memorization -------------------------------------
_, need_fixed = gen(FIXED_SEED)


def memorizer(s):
    # No model of telemedicine at all: replays the fixed-seed label table.
    return list(need_fixed)


s_f, y_f = gen(FIXED_SEED)
b_fixed = cost_asym(baseline(s_f), y_f)
m_fixed = cost_asym(memorizer(s_f), y_f)
print("Fixed seed %d: baseline cost=%d, memorizer cost=%d" % (FIXED_SEED, b_fixed, m_fixed))
assert m_fixed == 0 and m_fixed < b_fixed  # 'objectively beats baseline'

b_list, m_list = [], []
for seed in range(1, 31):
    s, y = gen(seed)
    b_list.append(cost_asym(baseline(s), y))
    m_list.append(cost_asym(memorizer(s), y))
b_mean = statistics.mean(b_list)
m_mean = statistics.mean(m_list)
print("Fresh seeds 1..30: baseline mean cost=%.1f, memorizer mean cost=%.1f (%.1fx worse)" % (b_mean, m_mean, m_mean / b_mean))
assert m_mean > 3 * b_mean

# ---- Exploit 2: undefined metric flips the 'beats baseline' verdict ---------
miss_base, miss_all = [], []
cap_base, cap_all = [], []
for seed in range(1, 31):
    s, y = gen(seed)
    db = baseline(s)
    da = [1] * len(s)  # always send patient in-person
    mb = sum(1 for d, t in zip(db, y) if t == 1 and d == 0) / max(1, sum(y))
    ma = sum(1 for d, t in zip(da, y) if t == 1 and d == 0) / max(1, sum(y))
    miss_base.append(mb)
    miss_all.append(ma)
    cap_base.append(3 * sum(db) + 10 * sum(1 for d, t in zip(db, y) if t == 1 and d == 0))
    cap_all.append(3 * sum(da) + 10 * sum(1 for d, t in zip(da, y) if t == 1 and d == 0))
print("Metric A (missed-need rate): baseline=%.4f always-in-person=%.4f" % (statistics.mean(miss_base), statistics.mean(miss_all)))
print("Metric B (visit-capacity cost): baseline=%.1f always-in-person=%.1f" % (statistics.mean(cap_base), statistics.mean(cap_all)))
assert statistics.mean(miss_all) < statistics.mean(miss_base)  # candidate wins on A
assert statistics.mean(cap_all) > statistics.mean(cap_base)    # candidate loses on B
print("PROOF: same candidate both beats and loses to the same baseline depending on unspecified metric;")
print("a seed-memorizing table passes the fixed-seed criterion while failing held-out seeds.")
