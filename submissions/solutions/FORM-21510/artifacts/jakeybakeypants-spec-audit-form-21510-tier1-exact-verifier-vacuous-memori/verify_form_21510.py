import random
import math
from fractions import Fraction

# Stdlib-only demonstration (no numpy needed).
# FORM-21510: tier1_formal + exact_numeric_verifier, criteria = 'Formal proof (Lean 4 / Coq)
# or exact algebraic/numeric verification with zero approximation'.
# The underlying topic is an empirical ML / cheminformatics perspective (predictive modeling
# for small-molecule drug discovery). The spec defines no theorem, no dataset, no split,
# no metric, no input schema.


def mock_exact_numeric_verifier(payload):
    """Faithful mock of the only thing the criteria define: exact (Fraction) recomputation
    with zero approximation of whatever numeric identity the payload asserts."""
    if payload['kind'] == 'identity':
        lhs = sum(Fraction(x) for x in payload['lhs'])
        return lhs == Fraction(payload['rhs'])
    if payload['kind'] == 'sse_on_dataset':
        data = payload['dataset']
        pred = payload['predictor']
        sse = sum((Fraction(pred(fp)) - Fraction(y)) ** 2 for fp, y in data)
        return sse == Fraction(payload['claimed_sse'])
    return False


# ---- Exploit 1: vacuous payload passes the 'exact verification' with zero relation to the problem
vac = {'kind': 'identity', 'lhs': [2, 2], 'rhs': 4}
print('Exploit 1: trivial identity 2+2=4 accepted as FORM-21510 solution:', mock_exact_numeric_verifier(vac))
assert mock_exact_numeric_verifier(vac)


# ---- Exploit 2: exact 'zero error' via memorization of the (unspecified, public) benchmark
def popcount(x):
    return bin(x).count('1')


MASK = random.Random(12345).getrandbits(64)


def make_set(seed, n):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        fp = r.getrandbits(64)  # toy 64-bit molecular fingerprint
        y = popcount(fp & MASK) + r.randint(-2, 2)  # integer activity with assay noise
        out.append((fp, y))
    return out


bench = make_set(0, 300)      # fixed 'benchmark' set; spec never says it is hidden or rotated
fresh = make_set(777, 3000)   # genuinely new molecules

table = dict(bench)
fallback = Fraction(sum(y for _, y in bench), len(bench))


def memorizer(fp):
    return table.get(fp, fallback)


def oracle(fp):
    # knows the true structure-activity relation, i.e. actually generalizes
    return popcount(fp & MASK)


claim = {'kind': 'sse_on_dataset', 'dataset': bench, 'predictor': memorizer, 'claimed_sse': 0}
ok = mock_exact_numeric_verifier(claim)
print('Exploit 2: lookup-table memorizer claims exact SSE == 0 on fixed benchmark, accepted:', ok)
assert ok


def rmse(pred, data):
    return math.sqrt(sum((float(pred(fp)) - y) ** 2 for fp, y in data) / len(data))


r_mem_bench = rmse(memorizer, bench)
r_mem_fresh = rmse(memorizer, fresh)
r_orc_fresh = rmse(oracle, fresh)
print('memorizer RMSE on benchmark   = %.4f (exact zero-approximation pass)' % r_mem_bench)
print('memorizer RMSE on fresh data  = %.4f' % r_mem_fresh)
print('oracle    RMSE on fresh data  = %.4f' % r_orc_fresh)
print('generalization gap ratio (memorizer/oracle) on fresh = %.2f' % (r_mem_fresh / r_orc_fresh))
assert r_mem_bench == 0.0
assert r_mem_fresh > 1.8 * r_orc_fresh

# ---- Exploit 3: the exact check is sensitive to representation, not science
# Same 'claim' is rejected if the verifier is fed floats that differ by 1 ulp-level noise,
# so exact equality cannot be applied to real model outputs; the spec gives no tolerance rule.
noisy = lambda fp: float(memorizer(fp)) + 1e-12
claim2 = {'kind': 'sse_on_dataset', 'dataset': bench, 'predictor': noisy, 'claimed_sse': 0}
print('Exploit 3: same perfect model with 1e-12 float noise rejected by zero-approximation rule:', not mock_exact_numeric_verifier(claim2))
assert not mock_exact_numeric_verifier(claim2)

print('CONCLUSION: tier1_formal/exact_numeric_verifier is vacuous (any true arithmetic identity passes), gameable by memorization of a fixed benchmark, and unusable for genuine empirical predictive-modeling challenges.')
