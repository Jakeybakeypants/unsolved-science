"""
FORM-21749 spec audit: reproduction of two concrete gaps.

The source paper (arXiv:2304.02868) is an empirical study of LLM performance
on text games. The catalog entry pairs it with tier1_formal /
exact_numeric_verifier, whose criteria demand a Lean/Coq proof or an exact
numeric check with zero approximation. The entry names no target quantity,
game suite, seeds or threshold, and the verifier directory is still 'pending'.

Demo A: with no target, an exact-arithmetic criterion is vacuously satisfiable.
Demo B: if a game score is used as the 'exact numeric' quantity, a fixed-seed
        memorizer gets exactly 1 (100%) but is not a general text-game player.
"""
from fractions import Fraction
import random


# ---------- Demo A: criteria as written accept an unrelated identity ----------
def criteria_as_written(lhs, rhs):
    # 'exact algebraic/numeric verification with zero approximation'
    # Nothing ties lhs/rhs to FORM-21749 or to LLM text-game ability.
    return isinstance(lhs, Fraction) and isinstance(rhs, Fraction) and lhs == rhs


vacuous = criteria_as_written(Fraction(1) + Fraction(1), Fraction(2))
print("A) unrelated identity 1+1==2 satisfies the exact-numeric criteria:", vacuous)
assert vacuous


# ---------- Demo B: fixed-seed overfitting in a toy deterministic text game ----------
STEPS, K = 6, 4


def make_game(seed):
    rng = random.Random(seed)
    return [rng.randrange(K) for _ in range(STEPS)]  # secret command per room


def play(actions, secret):
    progress = 0
    for a, s in zip(actions, secret):
        if a != s:
            break
        progress += 1
    return Fraction(progress, len(secret))  # exact rational score


FIXED_SEED = 0
memorized_walkthrough = make_game(FIXED_SEED)  # a lookup table, zero language ability

fixed_score = play(memorized_walkthrough, make_game(FIXED_SEED))
print("B) memorizer exact score on the fixed seed:", fixed_score,
      "(passes any 'plays well' threshold, with zero approximation)")
assert fixed_score == 1

held_out = [play(memorized_walkthrough, make_game(s)) for s in range(1, 2001)]
mean_held_out = sum(held_out) / len(held_out)
exact_expected = sum(Fraction(1, K ** i) for i in range(1, STEPS + 1)) / STEPS
print("   same agent, mean score on 2000 held-out seeds: %.4f" % float(mean_held_out))
print("   analytic expectation under chance (exact): %s = %.4f"
      % (exact_expected, float(exact_expected)))
assert float(mean_held_out) < 0.10

# The verdict flips with an arbitrary threshold and seed choice; neither is specified.
for thr in (Fraction(1, 2), Fraction(9, 10)):
    print("   threshold %s: fixed-seed pass=%s, held-out pass=%s"
          % (thr, fixed_score >= thr, mean_held_out >= thr))
    assert fixed_score >= thr and mean_held_out < thr

print("RESULT: criteria are vacuous or gameable; the empirical claim has no exact, seed-independent target.")
