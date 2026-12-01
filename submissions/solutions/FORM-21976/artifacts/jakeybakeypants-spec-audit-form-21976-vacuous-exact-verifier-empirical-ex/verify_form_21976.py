from fractions import Fraction
import random

# FORM-21976 is an empirical LLM-exam study, but it is routed to tier1_formal /
# exact_numeric_verifier ('formal proof or exact numeric verification').
# Stdlib only, so it runs without numpy.


def exact_numeric_verifier(claim):
    # Literal reading of the criteria: exact rational equality, zero approximation.
    # Nothing ties the claim to the source paper, an exam, a model, or a dataset.
    return Fraction(claim['lhs']) == Fraction(claim['rhs'])


print('=== A. Vacuous exact verification (no target quantity is defined) ===')
trivial = {'lhs': '1/2 + 1/2', 'rhs': '1'}
# Fraction() cannot parse expressions, so use pre-reduced rationals
trivial = {'lhs': '1', 'rhs': '1'}
print('Trivial claim 1 == 1 accepted:', exact_numeric_verifier(trivial))
flunk_claim = {'lhs': '3/10', 'rhs': '3/10'}  # 'LLM scored 30%, so it flunks'
pass_claim = {'lhs': '7/10', 'rhs': '7/10'}   # 'LLM scored 70%, so it passes'
ra = exact_numeric_verifier(flunk_claim)
rb = exact_numeric_verifier(pass_claim)
print('Contradictory claims both accepted:', ra, rb)
assert exact_numeric_verifier(trivial) and ra and rb

print()
print('=== B. Same graded answers, verdict flips with unspecified aggregation ===')
# Scores out of 10 for ONE model on the same 10 open questions, two graders.
A = [10, 10, 9, 9, 4, 4, 3, 3, 2, 2]
B = [8, 7, 7, 6, 4, 3, 3, 2, 1, 1]


def mean_frac(s):
    return Fraction(sum(s), 10 * len(s))


def median_val(s):
    t = sorted(s)
    n = len(t)
    return Fraction(t[n // 2 - 1] + t[n // 2], 2) if n % 2 == 0 else Fraction(t[n // 2])


def frac_q_ok(s, thr=5):
    return Fraction(sum(1 for x in s if x >= thr), len(s))


verdicts = {
    'grader A, mean>=50%': mean_frac(A) >= Fraction(1, 2),
    'grader B, mean>=50%': mean_frac(B) >= Fraction(1, 2),
    'pooled A+B, mean>=50%': mean_frac(A + B) >= Fraction(1, 2),
    'grader A, median>=5': median_val(A) >= 5,
    'grader A, >=60% of questions at >=5': frac_q_ok(A) >= Fraction(6, 10),
}
for k, v in verdicts.items():
    print('  %-40s -> %s' % (k, 'PASS' if v else 'FLUNK'))
print('  grader A mean = %s, grader B mean = %s, pooled = %s' % (
    mean_frac(A), mean_frac(B), mean_frac(A + B)))
assert any(verdicts.values()) and not all(verdicts.values())
print('Same answers yield both PASS and FLUNK under equally exact arithmetic.')

print()
print('=== C. Seed / run cherry-picking with identical true ability (p=0.5) ===')


def run_score(seed, n=20, p=0.5):
    r = random.Random(seed)
    return sum(1 for _ in range(n) if r.random() < p)


scores = {s: run_score(s) for s in range(2000)}
lo_seed = min(scores, key=lambda s: scores[s])
hi_seed = max(scores, key=lambda s: scores[s])
lo = Fraction(scores[lo_seed], 20)
hi = Fraction(scores[hi_seed], 20)
print('  worst seed %d -> exact score %s (%.2f)' % (lo_seed, lo, float(lo)))
print('  best  seed %d -> exact score %s (%.2f)' % (hi_seed, hi, float(hi)))
assert lo <= Fraction(3, 10) and hi >= Fraction(7, 10)
print('  A submitter can honestly exact-verify either the flunk claim or the pass')
print('  claim for the same simulated model; no seed, run-count, or grader is fixed.')

print()
print('PROOF COMPLETE: exact_numeric_verifier/tier1_formal is vacuous for FORM-21976')
print('and the underlying empirical exam outcome is underdetermined.')
