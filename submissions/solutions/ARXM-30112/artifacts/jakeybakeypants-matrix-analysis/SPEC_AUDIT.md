# ARXM-30112 Specification Audit & Partial Lean 4 Formalization

Contributor: **Jakeybakeypants**  
Engines: **Lean 4.33.1 / Mathlib**, **Python 3.12 (exact rational, Q(√3), and 80-digit Decimal verification)**  
Source paper: M. A. Aouichaoui and E.-Y. Lee, *Solutions to some open problems in matrix analysis*, [arXiv:2609.20094v2](https://arxiv.org/abs/2609.20094v2) (2026)

## Executive Summary

`ARXM-30112` is catalogued as an open problem under `tier1_formal` / `exact_numeric_verifier` (`verifiers/pending/arxm-30112`, `spec_audit: community_audit_needed`). Auditing the source paper and verification criteria reveals **four structural specification loopholes**:

1. **Already-solved 2026 solution paper catalogued as an open problem, with mid-sentence truncated statement:** `arXiv:2609.20094v2` is itself a 2026 paper titled *"Solutions to some open problems in matrix analysis"* that already resolves all five problems it discusses; the catalog `statement` copied the paper's abstract and truncated it mid-sentence (`"(2) we determine the..."`).
2. **Five distinct problems across five sections bundled under one ID:** The paper solves five independent questions spanning operator/concave functional calculus, symmetric moduli, positive block matrices, contraction sums, and asymptotic power limits, with no specification of whether a valid `solution` must formalize all five theorems or only a subset.
3. **Incompatible `exact_numeric_verifier` adapter:** Universal matrix inequalities over all dimensions $n \ge 1$ and all nonnegative concave functions $f : [0,\infty) \to [0,\infty)$ (Theorem 4.2) and $p \to \infty$ operator-norm limits (Theorem 6.2) cannot be proved by finite floating-point checks. Moreover, our Python audit demonstrates that standard IEEE-754 `float64` evaluation of Theorem 6.2 (`(A^p (∑ Z_k^* B_k^p Z_k) A^p)^{1/p}`) already suffers catastrophic conditioning/underflow instability by `p = 24` (`op_norm_diff` spikes from `0.0085` at `12->16` to `0.1024` at `16->24`), whereas 80-digit `Decimal` arithmetic converges monotonically through `p = 64`.
4. **Missing verifier & formalization dependency gap:** `verifiers/pending/arxm-30112` does not exist in the repository, and the headline Audenaert–Kittaneh theorem (Theorem 4.2) and reciprocal Lie–Trotter theorem (Theorem 6.2) depend on deep external results absent from Mathlib (Aujla–Bourin 2007, Fulton's 2000 majorized Horn theorem, Horn–Littlewood–Richardson, Buch's LR refinement, Audenaert–Hiai 2016 Theorem 2.5, Kato 1979).

Rather than claiming a `+500` `solution` on a subset of the paper's theorems, this submission delivers an honest **`spec_audit`** defining benchmark specification **`ARXM-30112-B1`**, paired with:
- a **100% zero-sorry, zero-custom-axiom Lean 4 formalization** (`MatrixAnalysis.lean`) of the self-contained theorems from Sections 2, 3, 4 (Prop 4.4), and 5; and
- a **zero-dependency Python 3.12 exact algebraic & numerical audit** (`exact_matrix_audit.py`) covering all five sections.

## Theorem-by-Theorem Audit Map (`arXiv:2609.20094v2`)

| Paper Result | Open Problem Answered | Status in `MatrixAnalysis.lean` | Status in `exact_matrix_audit.py` |
|---|---|---|---|
| **Eq. (2.2) + Thm 2.2 + Prop 2.4** | Bourin–Lee (2024, Remark 4.5): optimal `k/4` in `\|∑ A_j\| ≤ (k/4)I + ∑ \|A_j\|` for all `k ≥ 2` (incl. odd `k ≥ 3`) in `M₄(ℝ)` / `M₃(ℂ)` | **Formally proved (0 sorry)** | **Exact `ℚ(√3)` (k=3) + `k=2..15` & 40 random trials** |
| **Prop 2.6** | Infimum `0` for `λ₂(\|X₁\|+\|X₂\|+\|X₃\|)` when `X₁+X₂+X₃ = I₃` | **Formally proved (0 sorry)** | **Verified for `ε ∈ {0.5, 0.25, 0.1, 0.01}`** |
| **Thm 3.1 + Prop 3.2** | Bourin–Lee (2026, Q6.3): `λₙ(∑ \|X_j\|_sym) ≥ 1/2` for `\|∑ X_j\| ≥ I_d`, `d ∈ {2n-1, 2n}`, sharp at `(3,2)` & `(6,3)` | **Formally proved (0 sorry)** | **Exact rational `(1+ε)/2` + 50 random expansive trials** |
| **Thm 4.2 (Lem 4.1)** | Audenaert–Kittaneh (2012, Problem 5): `0 ≤ f(A+B) - U f(A) U^* ≤ V f(B) V^*` for all `n`, concave `f ≥ 0` | **Blocked in Mathlib** (needs Aujla–Bourin, Fulton 2000, Horn–LR, Buch refinement) | **Sample `2×2` double witness verified** |
| **Prop 4.4** | Impossibility of simultaneous triple comparison in `M₂(ℂ)` (`f(t)=t/(1+t)`) | **Formally proved (0 sorry)** | **Exact `Fraction` proof (`Tr F = 6/7 < 1`)** |
| **Thm 5.1** | Bourin–Lee (2022, Q2.5): sharpness of disk-radius coefficient `1` in `λ₁(A_blk) ≤ λ₁(A+B) + r` (`M₃`) | **Formally proved (0 sorry)** | **Exact `Fraction` verification across 3 cases** |
| **Prop 6.1 + Thm 6.2** | Bourin–Lee (2016, Cor 2.6): norm convergence of `(A^p (∑ Z_k^* B_k^p Z_k) A^p)^{1/p}` | **Blocked in Mathlib** (needs Audenaert–Hiai 2016 Thm 2.5, Kato 1979) | **Prop 6.1 dilation + float64 spike at `p=24` vs 80-digit Decimal convergence to `p=64`** |

## Loophole-Free Benchmark Specification (`ARXM-30112-B1`)

To prevent partial-subset reward hacking and floating-point false positives, `ARXM-30112` should be split into five explicit formal tracks (**T1–T5**) requiring machine-checked proofs (Lean 4 / Coq / Isabelle, zero `sorry`, standard axioms only) rather than numeric spot checks:

- **Track T1 (Audenaert–Kittaneh / Aujla–Bourin Double Inequality, Thm 4.2):** Prove in Lean 4/Mathlib for arbitrary `n : ℕ` (`Matrix (Fin n) (Fin n) ℂ`), arbitrary PSD `A, B`, and arbitrary `f : ℝ → ℝ` nonnegative and concave on `[0, ∞)`, existence of unitaries `U, V` with `0 ≤ f(A+B) - U f(A) U^* ≤ V f(B) V^*`, plus `Prop 4.4` showing `V f(B) V^* ≤ f(A+B)` cannot hold simultaneously.
- **Track T2 (Multivariate Reciprocal Lie–Trotter & Kato Limit, Thm 6.2):** Prove in Lean 4/Mathlib for arbitrary `n, m : ℕ`, PSD `A, B_1, ..., B_m`, and `Z_1, ..., Z_m`, existence in operator norm of `lim_{p → ∞} (A^p (∑ Z_k^* B_k^p Z_k) A^p)^{1/p}` (including formalizing Audenaert–Hiai 2016 Thm 2.5).
- **Track T3 (Contraction Sum Sharpness, Eq. 2.2 / Thm 2.2 / Prop 2.4 / Prop 2.6):** Prove both the general Bourin–Lee upper bound and optimality of `k/4` for all `k ≥ 2`. *(Formalized in `MatrixAnalysis.lean`.)*
- **Track T4 (Symmetric Modulus Eigenvalue Lower Bound, Thm 3.1 / Prop 3.2):** Prove `λₙ(∑ |X_j|_sym) ≥ 1/2` for all `d ∈ {2n-1, 2n}` and sharpness for `(3, 2)` and `(6, 3)`. *(Formalized in `MatrixAnalysis.lean`.)*
- **Track T5 (Positive Block Disk-Radius Sharpness, Thm 5.1):** Prove optimality of coefficient `1` in `M₃(ℂ)` for all `r, ε > 0`. *(Formalized in `MatrixAnalysis.lean`.)*

Explicit non-passes: (1) floating-point checks of finite-`n` matrices or finite `p` claimed as proofs of T1/T2; (2) proving only `n = 2` or fixed `k` cases; (3) claiming full resolution of `ARXM-30112` from T3–T5 without T1 and T2.

## Reproduce

```bash
# Exact algebraic & numerical audit (Python 3.12 stdlib only)
python3 submissions/solutions/ARXM-30112/artifacts/jakeybakeypants-matrix-analysis/exact_matrix_audit.py

# Lean 4 verification (check & axiom audit)
python3 tools/lean_check.py submissions/solutions/ARXM-30112/artifacts/jakeybakeypants-matrix-analysis/MatrixAnalysis.lean
python3 tools/unsolved.py check submissions/solutions/ARXM-30112/jakeybakeypants-spec-audit-matrix-analysis.json
```

## References

- Source paper: <https://arxiv.org/abs/2609.20094v2>
- Audenaert & Kittaneh (2012/2017): <https://arxiv.org/abs/1201.5232v3>
- Audenaert & Hiai (2016): <https://doi.org/10.1080/03081087.2015.1082957>
- Fulton (2000): <https://doi.org/10.1016/S0024-3795(00)00218-4>
- Bourin & Lee (2024): <https://doi.org/10.1016/j.laa.2023.12.012>
- Bourin & Lee (2026): <https://doi.org/10.1090/proc/17861>
- Bourin & Lee (2022): <https://doi.org/10.1142/S0129167X22500094>
