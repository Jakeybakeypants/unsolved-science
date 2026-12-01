import math
import random

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20580 asks about 'immunogenicity of a third COVID-19 vaccine dose co-administered
# with influenza vaccine' but fixes NO endpoint, NO non-inferiority margin, NO population,
# NO antigen direction, and its verifier (protocol_peer_review, tier3_hybrid_lab,
# verifier_repo 'pending') has no executable acceptance rule.
# Below: the same simulated trial data is 'non-inferior' or 'inferior' depending on which
# unspecified endpoint/margin the submitter picks, and picking the best one inflates the
# false-positive rate when co-administration is truly inferior.

LOG10_4 = math.log10(4.0)


def simulate(rng, n, shift):
    """Return (gmt_lower_ratio_ci, seroresponse_diff_lower_ci_pieces)."""
    ctrl_post, co_post = [], []
    ctrl_sr = co_sr = 0
    for _ in range(n):
        b = rng.gauss(2.0, 0.4)
        boost = rng.gauss(0.9, 0.5)
        ctrl_post.append(b + boost)
        ctrl_sr += 1 if boost >= LOG10_4 else 0
    for _ in range(n):
        b = rng.gauss(2.0, 0.4)
        boost = rng.gauss(0.9, 0.5) + shift
        co_post.append(b + boost)
        co_sr += 1 if boost >= LOG10_4 else 0
    m1 = sum(ctrl_post) / n
    m2 = sum(co_post) / n
    v1 = sum((x - m1) ** 2 for x in ctrl_post) / (n - 1)
    v2 = sum((x - m2) ** 2 for x in co_post) / (n - 1)
    se = math.sqrt(v1 / n + v2 / n)
    d = m2 - m1  # log10 GMT ratio (coadmin / control)
    gmt_lower = d - 1.96 * se  # lower 95% CI of log10 ratio
    p1 = ctrl_sr / n
    p2 = co_sr / n
    sr_d = p2 - p1
    sr_se = math.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n)
    sr_lower = sr_d - 1.96 * sr_se
    return d, gmt_lower, sr_d, sr_lower


def verdicts(res):
    d, gl, srd, srl = res
    return {
        'GMT ratio LB > 0.67': gl > math.log10(0.67),
        'GMT ratio LB > 0.50': gl > math.log10(0.50),
        'Seroresp diff LB > -10%': srl > -0.10,
        'Seroresp diff LB > -15%': srl > -0.15,
        'Seroresp diff LB > -20%': srl > -0.20,
    }


print('=== Part A: one dataset, endpoint-dependent verdict (true GMT ratio 0.85) ===')
n = 100
shift_mild = math.log10(0.85)
found = None
for seed in range(500):
    rng = random.Random(seed)
    res = simulate(rng, n, shift_mild)
    v = verdicts(res)
    if (not v['GMT ratio LB > 0.67']) and v['GMT ratio LB > 0.50'] and v['Seroresp diff LB > -20%']:
        found = (seed, res, v)
        break
if found:
    seed, res, v = found
    print('seed', seed, 'observed GMT ratio = %.3f' % (10 ** res[0]),
          'seroresponse diff = %.3f' % res[2])
    for k, val in v.items():
        print('  %-28s -> %s' % (k, 'NON-INFERIOR' if val else 'INFERIOR'))
    print('  Same data, opposite conclusions: the spec does not say which endpoint/margin counts.')
else:
    print('no divergent seed found in 500 (unexpected)')

print()
print('=== Part B: truly inferior co-administration (true GMT ratio 0.60 < 0.67) ===')
shift_bad = math.log10(0.60)
trials = 1500
prespec = 0
any_pass = 0
per_endpoint = {}
for t in range(trials):
    rng = random.Random(10000 + t)
    res = simulate(rng, n, shift_bad)
    v = verdicts(res)
    for k, val in v.items():
        per_endpoint[k] = per_endpoint.get(k, 0) + (1 if val else 0)
    if v['GMT ratio LB > 0.67']:
        prespec += 1
    if any(v.values()):
        any_pass += 1
for k, c in per_endpoint.items():
    print('  false-pass rate, %-28s %.3f' % (k, c / trials))
print('pre-specified single endpoint (GMT LB>0.67) false-pass: %.3f' % (prespec / trials))
print('best-of-5 endpoint/margin shopping false-pass:          %.3f' % (any_pass / trials))
if prespec > 0:
    print('inflation factor: %.1fx' % ((any_pass / trials) / (prespec / trials)))
else:
    print('inflation factor: prespecified false-pass was 0 (infinite inflation)')

print()
print('=== Part C: fixed-seed overfitting of a truly inferior effect ===')
lucky = None
for seed in range(5000):
    rng = random.Random(seed)
    res = simulate(rng, n, shift_bad)
    if verdicts(res)['GMT ratio LB > 0.67']:
        lucky = seed
        break
print('first seed that falsely passes the standard 0.67 criterion with a TRUE ratio of 0.60:', lucky)
print('A local-run (compute_runs_on=contributor_local) submitter can cherry-pick seed/endpoint;')
print('the adapter protocol_peer_review has no pinned seed, endpoint, margin or dataset.')
