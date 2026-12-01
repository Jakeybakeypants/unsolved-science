import random
import math

# Toy model of 'implementation monitoring in schools': each round a monitor audits
# B of S schools and scores a detection when an audited school has a low-fidelity event.
S = 20
T = 50
B = 3
P_EVENT = 0.2
FIXED_SEED = 12345


def gen_events(seed):
    rng = random.Random(seed)
    return [[rng.random() < P_EVENT for _ in range(S)] for _ in range(T)]


def score(policy_picks, events):
    total = 0
    for t in range(T):
        for s in policy_picks[t]:
            if events[t][s]:
                total += 1
    return total


def baseline_picks(seed):
    rng = random.Random(seed + 999983)
    return [rng.sample(range(S), B) for _ in range(T)]


def overfit_picks(seed):
    # Replays the benchmark's fixed seed and audits exactly the schools that will have events.
    ev = gen_events(seed)
    picks = []
    for t in range(T):
        hit = [s for s in range(S) if ev[t][s]][:B]
        rest = [s for s in range(S) if s not in hit]
        picks.append(hit + rest[: B - len(hit)])
    return picks


def main():
    ev_fixed = gen_events(FIXED_SEED)
    base_fixed = score(baseline_picks(FIXED_SEED), ev_fixed)
    over_fixed = score(overfit_picks(FIXED_SEED), ev_fixed)
    print("Fixed-seed benchmark (seed=%d):" % FIXED_SEED)
    print("  random baseline detections : %d" % base_fixed)
    print("  seed-memorizing 'method'   : %d  (max possible %d)" % (over_fixed, T * B))
    print("  beats baseline by          : %.1fx" % (over_fixed / max(base_fixed, 1)))

    frozen = overfit_picks(FIXED_SEED)
    n = 300
    over_scores = []
    base_scores = []
    for k in range(n):
        sd = 1000 + k
        ev = gen_events(sd)
        over_scores.append(score(frozen, ev))
        base_scores.append(score(baseline_picks(sd), ev))
    mo = sum(over_scores) / n
    mb = sum(base_scores) / n
    sd_o = math.sqrt(sum((x - mo) ** 2 for x in over_scores) / (n - 1))
    expected = T * B * P_EVENT
    print("Fresh seeds (n=%d):" % n)
    print("  random baseline mean       : %.2f" % mb)
    print("  memorized method mean      : %.2f (sd %.2f)" % (mo, sd_o))
    print("  analytic chance level      : %.2f" % expected)

    assert over_fixed > 2 * base_fixed
    assert abs(mo - expected) < 3.0
    print("PROOF: the fixed-seed 'win' is pure leakage; with no real signal it vanishes on fresh seeds.")
    print("Also, 'the public baseline' is undefined, so any baseline can be chosen to make a claim pass.")


main()
