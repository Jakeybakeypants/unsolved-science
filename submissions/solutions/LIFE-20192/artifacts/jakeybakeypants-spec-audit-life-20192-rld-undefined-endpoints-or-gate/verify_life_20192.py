import math
import random

# Stdlib only. Demonstrates four concrete spec defects in LIFE-20192
# (radial longitudinal dysplasia, tier3_hybrid_lab / protocol_peer_review).

# ---------------------------------------------------------------
# Part A: 'recurrence' has no operational definition (angle threshold, follow-up time).
# Same two simulated cohorts, different admissible definitions -> opposite winners.
# ---------------------------------------------------------------
def make_cohort(rng, n, a0_mu, a0_sd, r_mu, r_sd):
    out = []
    for _ in range(n):
        a0 = rng.gauss(a0_mu, a0_sd)
        r = max(0.0, rng.gauss(r_mu, r_sd))
        out.append((a0, r))
    return out

def recurrence_rate(cohort, thr, t):
    return sum(1 for a0, r in cohort if a0 + r * t > thr) / len(cohort)

def part_a():
    rng = random.Random(7)
    A = make_cohort(rng, 2000, 12.0, 5.0, 6.0, 2.0)  # great initial correction, fast relapse
    B = make_cohort(rng, 2000, 20.0, 5.0, 2.0, 1.0)  # weaker correction, slow relapse
    winners = {"A": 0, "B": 0, "tie": 0}
    rates = []
    print("Part A: recurrence rate by (threshold deg, follow-up yr): A vs B")
    for thr in (15, 20, 30, 40):
        for t in (1, 3, 5):
            ra = recurrence_rate(A, thr, t)
            rb = recurrence_rate(B, thr, t)
            rates += [ra, rb]
            if abs(ra - rb) < 0.02:
                w = "tie"
            else:
                w = "A" if ra < rb else "B"
            winners[w] += 1
            print("  thr=%2d t=%d  A=%.3f  B=%.3f  better=%s" % (thr, t, ra, rb, w))
    print("  winner counts:", winners)
    print("  reported recurrence for the SAME procedure A ranges %.3f to %.3f" % (
        min(recurrence_rate(A, th, t) for th in (15, 20, 30, 40) for t in (1, 3, 5)),
        max(recurrence_rate(A, th, t) for th in (15, 20, 30, 40) for t in (1, 3, 5))))
    assert winners["A"] > 0 and winners["B"] > 0
    return winners

# ---------------------------------------------------------------
# Part B: no required stratification by severity (Bayne-Klug type) -> Simpson's paradox.
# ---------------------------------------------------------------
def part_b():
    # (good_outcomes, n) per severity stratum
    X = {"mild": (81, 87), "severe": (192, 263)}
    Y = {"mild": (234, 270), "severe": (55, 80)}
    def tot(d):
        return sum(v[0] for v in d.values()), sum(v[1] for v in d.values())
    print("Part B: Simpson's paradox with unstratified outcome comparison")
    for s in ("mild", "severe"):
        print("  %-6s X=%.3f  Y=%.3f" % (s, X[s][0] / X[s][1], Y[s][0] / Y[s][1]))
        assert X[s][0] / X[s][1] > Y[s][0] / Y[s][1]
    xg, xn = tot(X)
    yg, yn = tot(Y)
    print("  pooled X=%.3f  Y=%.3f" % (xg / xn, yg / yn))
    assert xg / xn < yg / yn
    print("  X wins in every stratum but loses pooled; a surgeon choosing case-mix controls the verdict")

# ---------------------------------------------------------------
# Part C: Stage-2 gate is 'experimental lab confirmation OR expert review'.
# ---------------------------------------------------------------
def spec_accepts(stage1_in_silico_ok, lab_confirmation, expert_review):
    # literal reading of verification.criteria
    return stage1_in_silico_ok and (lab_confirmation or expert_review)

def part_c():
    ok = spec_accepts(True, False, True)
    print("Part C: submission with ZERO experimental/clinical data accepted by literal criteria:", ok)
    assert ok
    # Also: stage 1 'in-silico screening' has no defined input/output for a surgical problem
    ok2 = spec_accepts(True, False, True) == spec_accepts(True, True, False)
    print("  lab-confirmed and expert-opinion-only paths are indistinguishable to the gate:", ok2)
    assert ok2

# ---------------------------------------------------------------
# Part D: three goals (recurrence, growth, function), no aggregation rule.
# ---------------------------------------------------------------
def part_d():
    S = {
        "S1_anti_recurrence": (0.95, 0.20, 0.50),
        "S2_growth_preserving": (0.40, 0.95, 0.50),
        "S3_function_first": (0.40, 0.30, 0.95),
    }
    wins = {k: 0 for k in S}
    grid = [i / 10 for i in range(11)]
    n = 0
    for w1 in grid:
        for w2 in grid:
            w3 = round(1 - w1 - w2, 10)
            if w3 < -1e-9:
                continue
            n += 1
            sc = {k: w1 * v[0] + w2 * v[1] + w3 * v[2] for k, v in S.items()}
            best = max(sc, key=sc.get)
            wins[best] += 1
    print("Part D: weight vectors tested=%d, winners=%s" % (n, wins))
    assert all(v > 0 for v in wins.values())

if __name__ == "__main__":
    part_a()
    part_b()
    part_c()
    part_d()
    print("PROOF COMPLETE: LIFE-20192 criteria leave recurrence/growth/function endpoints, "
          "cohort stratification, aggregation and the lab-vs-opinion gate undefined; "
          "verdicts are controllable by the submitter.")
