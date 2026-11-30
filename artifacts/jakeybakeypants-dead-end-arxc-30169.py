"""ARXC-30169 dead end: toy test of a bridging ranker vs engagement ranker. Stdlib only, seed 0.

Two groups (A: 600 users, B: 400). 200 items. Each item has approval prob pA,pB per group.
Engagement score = overall approval rate; bridging score = min(approval_A, approval_B).
Measure: how many of the top-20 items have BOTH group approval rates >= 0.5 ("bridging items")
under each ranker, using N=5 sampled ratings per ... (full user votes, 1000 users).
Then repeat with sparse feedback: each item rated by only m random users.
"""
import random

random.seed(0)
NA, NB, NI = 600, 400, 200
items = []
for _ in range(NI):
    kind = random.random()
    if kind < 0.4:
        pa, pb = random.uniform(0.6, 0.95), random.uniform(0.05, 0.4)
    elif kind < 0.6:
        pa, pb = random.uniform(0.05, 0.4), random.uniform(0.6, 0.95)
    else:
        pa, pb = random.uniform(0.2, 0.8), random.uniform(0.2, 0.8)
    items.append((pa, pb))
true_bridge = {i for i, (a, b) in enumerate(items) if a >= .5 and b >= .5}
print("true bridging items:", len(true_bridge))


def run(m):
    sc_e, sc_b = [], []
    for i, (pa, pb) in enumerate(items):
        na = max(1, round(m * NA / (NA + NB))) if m else NA
        nb = max(1, m - na + 1) if m else NB
        ra = sum(random.random() < pa for _ in range(na)) / na
        rb = sum(random.random() < pb for _ in range(nb)) / nb
        sc_e.append(((ra * na + rb * nb) / (na + nb), i))
        sc_b.append((min(ra, rb), i))
    out = []
    for sc in (sc_e, sc_b):
        top = [i for _, i in sorted(sc, reverse=True)[:20]]
        out.append(sum(i in true_bridge for i in top))
    return out


for m in (0, 50, 10, 4):
    trials = [run(m) for _ in range(200)]
    e = sum(t[0] for t in trials) / 200
    b = sum(t[1] for t in trials) / 200
    print(f"ratings/item={'all' if m == 0 else m}: avg true-bridging items in top20  engagement={e:.2f} bridging={b:.2f}")
