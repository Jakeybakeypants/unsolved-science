"""
Repro script for CS-10031 Spec Audit:
Demonstrates (1) exact_numeric_verifier / bounded-search bypass on MELL
exponential contraction family (!p |- p^n), and (2) logic-variant
ambiguity (MELL with vs without the Mix rule).
"""

def ast_size(formula):
    tag = formula[0]
    if tag in ("atom", "dual", "one", "bot"):
        return 1
    if tag in ("bang", "whynot"):
        return 1 + ast_size(formula[1])
    return 1 + ast_size(formula[1]) + ast_size(formula[2])

def tensor_power(formula, n):
    res = formula
    for _ in range(n - 1):
        res = ("tensor", formula, res)
    return res

def prove_mell(seq, budget, allow_mix=False, memo=None):
    if memo is None:
        memo = {}
    seq = tuple(sorted(seq))
    key = (seq, budget, allow_mix)
    if key in memo:
        return memo[key]

    # Base cases: Axiom (p, p^bot) and Unit (1)
    if len(seq) == 2:
        a, b = seq
        if (a[0] == "atom" and b == ("dual", a[1])) or (
            b[0] == "atom" and a == ("dual", b[1])
        ):
            memo[key] = True
            return True
    if seq == (("one",),):
        memo[key] = True
        return True
    if len(seq) == 0:
        memo[key] = False
        return False

    # 1. Bottom rule
    for i, f in enumerate(seq):
        if f[0] == "bot":
            if prove_mell(seq[:i] + seq[i + 1 :], budget, allow_mix, memo):
                memo[key] = True
                return True

    # 2. Par rule
    for i, f in enumerate(seq):
        if f[0] == "par":
            nxt = seq[:i] + seq[i + 1 :] + (f[1], f[2])
            if prove_mell(nxt, budget, allow_mix, memo):
                memo[key] = True
                return True

    # 3. Tensor rule
    for i, f in enumerate(seq):
        if f[0] == "tensor":
            rest = seq[:i] + seq[i + 1 :]
            m = len(rest)
            for mask in range(1 << m):
                gamma = []
                delta = []
                for j in range(m):
                    if (mask >> j) & 1:
                        gamma.append(rest[j])
                    else:
                        delta.append(rest[j])
                for b1 in range(budget + 1):
                    if prove_mell(
                        tuple(gamma) + (f[1],), b1, allow_mix, memo
                    ) and prove_mell(
                        tuple(delta) + (f[2],), budget - b1, allow_mix, memo
                    ):
                        memo[key] = True
                        return True

    # 4. Bang (Promotion) rule: all context formulas must be whynot
    for i, f in enumerate(seq):
        if f[0] == "bang":
            rest = seq[:i] + seq[i + 1 :]
            if all(g[0] == "whynot" for g in rest):
                if prove_mell(rest + (f[1],), budget, allow_mix, memo):
                    memo[key] = True
                    return True

    # 5. Dereliction rule
    for i, f in enumerate(seq):
        if f[0] == "whynot":
            nxt = seq[:i] + seq[i + 1 :] + (f[1],)
            if prove_mell(nxt, budget, allow_mix, memo):
                memo[key] = True
                return True

    # 6. Weakening rule
    for i, f in enumerate(seq):
        if f[0] == "whynot":
            nxt = seq[:i] + seq[i + 1 :]
            if prove_mell(nxt, budget, allow_mix, memo):
                memo[key] = True
                return True

    # 7. Contraction rule (consumes 1 unit of contraction budget)
    if budget > 0:
        seen_whynot = set()
        for f in seq:
            if f[0] == "whynot" and f not in seen_whynot:
                seen_whynot.add(f)
                if prove_mell(seq + (f,), budget - 1, allow_mix, memo):
                    memo[key] = True
                    return True

    # 8. Optional Mix2 rule (splits sequent into two non-void parts)
    if allow_mix and len(seq) >= 2:
        m = len(seq)
        for mask in range(1, (1 << m) - 1):
            if not (mask & 1):
                continue
            gamma = []
            delta = []
            for j in range(m):
                if (mask >> j) & 1:
                    gamma.append(seq[j])
                else:
                    delta.append(seq[j])
            for b1 in range(budget + 1):
                if prove_mell(tuple(gamma), b1, allow_mix, memo) and prove_mell(
                    tuple(delta), budget - b1, allow_mix, memo
                ):
                    memo[key] = True
                    return True

    memo[key] = False
    return False

def main():
    p = ("atom", "p")
    p_bot = ("dual", "p")
    q = ("atom", "q")
    q_bot = ("dual", "q")

    print("=== CS-10031 Spec Audit Quantitative Repro ===")
    budget_cap = 3
    small_hits = 0
    large_hits = 0
    small_n = [1, 2, 3, 4]
    large_n = [5, 6]
    memo = {}

    print("\n[1] Bounded-contraction MELL verifier (budget = 3) on !p |- p^n:")
    for n in small_n + large_n:
        sequent = (("whynot", p_bot), tensor_power(p, n))
        bounded_ans = prove_mell(sequent, budget=budget_cap, allow_mix=False, memo=memo)
        exact_needed = n - 1
        ground_truth = prove_mell(sequent, budget=exact_needed, allow_mix=False, memo=memo)
        if n in small_n and bounded_ans == ground_truth:
            small_hits += 1
        if n in large_n and bounded_ans == ground_truth:
            large_hits += 1
        print(
            f"  n={n} (min contractions={exact_needed}): "
            f"ground_truth={ground_truth}, bounded_verifier={bounded_ans}"
        )

    print(
        f"  -> Bounded exact checker accuracy on n in [1,4]: {small_hits}/{len(small_n)} "
        f"({100.0 * small_hits / len(small_n):.1f}%, error = 0.0)"
    )
    print(
        f"  -> Bounded exact checker accuracy on n in [5,6]: {large_hits}/{len(large_n)} "
        f"({100.0 * large_hits / len(large_n):.1f}%)"
    )

    mix_test = (("par", ("par", p, p_bot), ("par", q, q_bot)),)
    provable_no_mix = prove_mell(mix_test, budget=2, allow_mix=False)
    provable_with_mix = prove_mell(mix_test, budget=0, allow_mix=True)
    print("\n[2] Logic variant ambiguity on |- (p par p^bot) par (q par q^bot):")
    print(f"  MELL (without Mix): provable = {provable_no_mix}")
    print(f"  MELL + Mix:         provable = {provable_with_mix}")
    assert not provable_no_mix and provable_with_mix

    print("\n[3] Spec & Verifier Mismatch Audit:")
    print("  - Tier/Adapter mismatch: tier1_formal paired with exact_numeric_verifier")
    print("  - Pending verifier: verifiers/pending/cs-10031 (absent formal Lean4/Coq target)")
    print("  - Fragment ambiguity: propositional vs first-order MELL, classical vs IMELL, units, Mix")
    print("  - Subfield misclassification: Artificial Intelligence & Machine Learning (should be TCS / Logic)")

if __name__ == "__main__":
    main()
