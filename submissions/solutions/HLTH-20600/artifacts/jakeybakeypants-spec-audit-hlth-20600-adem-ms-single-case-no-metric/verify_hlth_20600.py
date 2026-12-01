import math

CRITERIA = ("Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review.")
TITLE = ("Acute disseminated encephalomyelitis and multiple sclerosis: open questions "
         "of differential diagnosis demonstrated by the example of a clinical case")


def sf(k, n, p):
    # P(X >= k) for X ~ Bin(n, p)
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def cp_lower(k, n, alpha=0.05):
    if k == 0:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if sf(k, n, mid) < alpha / 2:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def cp_upper(k, n, alpha=0.05):
    if k == n:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if (1 - sf(k + 1, n, mid)) > alpha / 2:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


print("=== HLTH-20600 spec audit ===")

# ---- Part A: literal criteria logic -------------------------------------
print("\n[A] Literal pass logic of verification.criteria")
has_number = any(ch.isdigit() for ch in CRITERIA)
print("criteria contains any numeric threshold/metric:", has_number)
assert not has_number


def passes(stage1_screen_ok, lab_confirmed, expert_review_ok):
    # direct reading: stage 1 AND (lab OR expert)
    return stage1_screen_ok and (lab_confirmed or expert_review_ok)


lab_free_pass = passes(True, False, True)
print("pass with NO lab experiment (expert_review only):", lab_free_pass)
assert lab_free_pass
print("Problem is a clinical differential-diagnosis case (ADEM vs MS); there is")
print("no defined in-silico observable for stage 1, so stage 1 is any unfalsifiable")
print("script, and tier3_hybrid_lab collapses to subjective expert review.")

# ---- Part B: n = 1 case cannot discriminate any decision rule -----------
print("\n[B] Single-case target: any rule is indistinguishable")
lo, hi = cp_lower(1, 1), cp_upper(1, 1)
print("Exact 95%% Clopper-Pearson CI for 1/1 correct: [%.4f, %.4f]" % (lo, hi))
assert lo < 0.05 and hi == 1.0

true_label_options = ["ADEM", "MS"]
rules = {"always-ADEM": lambda: "ADEM", "always-MS": lambda: "MS"}
for lab in true_label_options:
    res = {name: (f() == lab) for name, f in rules.items()}
    print("if the case truth is %-4s -> %s" % (lab, res))
    assert any(res.values())
# On a realistic population (50/50 ADEM:MS), both constant rules have accuracy 0.5
# yet one of them scores 100% on the single case, a trivial gaming path.
print("A coin-flip 'diagnostic algorithm' passes the single case with prob = 0.5")
print("A constant rule matching the published case label passes with prob = 1.0")

# ---- Part C: cases needed to make the claim identifiable ----------------
print("\n[C] Cases required to separate a useful rule from chance")
n_all_correct = next(n for n in range(1, 50) if cp_lower(n, n) > 0.5)
print("Min n (all correct) for 95%% CI lower bound > 0.5: %d" % n_all_correct)
assert n_all_correct == 6

found = None
for n in range(5, 200):
    c = next((c for c in range(n + 1) if sf(c, n, 0.5) <= 0.05), None)
    if c is None:
        continue
    power = sf(c, n, 0.85)
    if power >= 0.8:
        found = (n, c, power)
        break
print("Min n for one-sided exact test (alpha=0.05) to detect 85%% accuracy vs 50%% "
      "chance with power>=0.8: n=%d (critical k=%d, power=%.3f)" % found)
assert found[0] > 1

print("\nCONCLUSION: the spec fixes no case set, no label source, no accuracy/")
print("sensitivity metric, no threshold, no sample size, and lets 'expert review'")
print("replace the lab stage; with n=1 every rule is statistically indistinguishable.")
