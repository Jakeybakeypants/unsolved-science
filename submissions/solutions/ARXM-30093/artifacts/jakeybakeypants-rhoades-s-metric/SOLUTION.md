# ARXM-30093: S-Metric Solutions to Rhoades' Discontinuity Problem and the Fixed-Circle Problem

- Contributor: **Jakeybakeypants**
- Formalization: **Lean 4** (checked locally against **Lean 4.33.1** / **Mathlib v4.33.1**; repository CI targets **Lean 4.36.0**)
- Assistance: **Antigravity / Gemini**

## Result and scope

The catalogue entry points to Nihal Özgür and Nihal Taş, *A New Solution to the Rhoades' Open Problem with an Application*, `arXiv:1910.12304v1`, which investigates:

1. **Rhoades' Open Problem (1988)** in complete $S$-metric spaces via a Zamfirescu-type expression $M_z^S(x, y)$ (Section 2 of `arXiv:1910.12304v1`), aiming to guarantee a unique fixed point without forcing continuity at the fixed point; and
2. **The Fixed-Circle and Fixed-Disc Problem** in $S$-metric spaces via $\mathcal{S}$-Zamfirescu type $x_0$-mappings (Section 3 of `arXiv:1910.12304v1`).

Formalizing all statements of `arXiv:1910.12304v1` in [RhoadesSMetric.lean](RhoadesSMetric.lean) (zero `sorry`, 127 declarations audited with `propext`, `Classical.choice`, `Quot.sound` only) settles the claims completely and reveals a sharp structural distinction between the preprint's Section 2 and Section 3 results:

- **Section 2 repaired fixed-point theorem & continuity obstruction (`thm1_fixed_point`, `thm1_forces_continuity`, `thm1_fails_without_phi_zero`, `thm4_metric_fixed_point_and_continuity`)**:
  - Supplying $\varphi(0) = 0$ (without which existence, uniqueness, and the continuity equivalence all fail for $a=b=c=0$) and replacing the circular inequality in the paper's Jachymski step with a non-circular $c \le 1/2$ contraction bound, every self-mapping satisfying Theorem 2.1 of `arXiv:1910.12304v1` has a unique fixed point (`thm1_fixed_point`), and likewise for its ordinary-metric specialization Theorem 2.5 (`thm4_metric_fixed_point_and_continuity`).
  - However, we prove in `thm1_forces_continuity` that any mapping satisfying Condition `(i)` of Theorem 2.1 (with $\varphi(0)=0$, or $a>0$, or $c>0$) obeys
    $$\mathcal{S}(Tx, Tx, u) \le \max\!\left\{a,\; \frac{2b}{2-b},\; \frac{c}{2-c}\right\} \mathcal{S}(x, x, u)$$
    at its fixed point $u$, with constant $< 2$. Consequently **$T$ is automatically continuous at $u$** and $M_z^S(x, u) \to 0$ always holds; Theorem 2.1's `b / 2` scaling thus prevents fixed-point discontinuity rather than allowing it. Example 2.2 (`example2_2_discrete_vs_real`) is continuous on $\{0, 2, 4, 8\}$ (because $4$ is isolated) and violates Condition `(i)` at $(9/2, 4)$ when extended to $\mathbb{R}$.
  - Theorem 2.4 (`thm3_power_iff_false`, power contraction $T^m$) is **false** as stated: on $(\mathbb{R}, \mathcal{S}_{\text{real}})$ with $m = 2$, $a = 3/4$, $b = c = 0$, $\varphi(t) = t/2$, the map $T(x) = 1$ on $(0, 1)$ and $0$ elsewhere satisfies $T^2 \equiv 0$, has unique fixed point $0$, and obeys $\lim_{x \to 0} M_z^{S^*}(x, 0) = 0$, yet $T$ is discontinuous at $0$.

- **Genuine $S$-metric solution to Rhoades' Open Problem (`rhoades_S_metric_solution`, `rhoades_discontinuous_witness`)**:
  - Using the unscaled Pant–Rhoades $S$-metric control
    $$M_R^S(x, y) := \max\Big\{\mathcal{S}(x, x, y),\; \mathcal{S}(x, x, Tx),\; \mathcal{S}(y, y, Ty),\; \tfrac{1}{3}[\mathcal{S}(x, x, Ty) + \mathcal{S}(y, y, Tx)]\Big\},$$
    we prove in `rhoades_S_metric_solution` that every self-mapping on a nonempty complete $S$-metric space satisfying Conditions `(i)` ($\varphi(0) = 0$, $\varphi(t) < t$ for $t > 0$) and `(ii)` ($\varepsilon$-$\delta$ Meir–Keeler condition) has a **unique fixed point $u$**, and **$T$ is discontinuous at $u$ if and only if $\lim_{x \to u} M_R^S(x, u) \neq 0$** (`(¬ SContinuousAt M T u) ↔ ¬ STendstoZeroAt M (fun x => M_Rhoades M T x u) u`).
  - Moreover, `rhoades_discontinuous_witness` constructs an explicit map $T(x) = 1$ ($x \le 1$), $0$ ($x > 1$) on the non-discrete complete $S$-metric space $([0, 2], \mathcal{S}_{\text{real}})$ satisfying all hypotheses with unique fixed point $u = 1$ and verified discontinuity at $u = 1$.

- **Section 3 Fixed-Circle and Fixed-Disc Application (`fixed_circle_theorem`, `fixed_disc_theorem`, `example3_4_fixed_circle_and_disc`)**:
  - Proves Theorem 3.2 and Corollary 3.3 of `arXiv:1910.12304v1` completely in Lean 4: every $\mathcal{S}$-Zamfirescu type $x_0$-mapping satisfying $\mathcal{S}(Tx, Tx, x_0) \le \rho$ on $C_{x_0, \rho}^S$ (respectively $D_{x_0, \rho}^S$) fixes the entire circle (respectively disc), and verifies Example 3.4 on $\mathbb{R}$ ($a = 1/2, b = 0, \rho = 2$, fixing $[-1, 1]$).

## Theorem map

All definitions and proofs live in [RhoadesSMetric.lean](RhoadesSMetric.lean):

| Declaration | Line | Role |
|---|---:|---|
| `SMetricSpace`, `symm_diag`, `tri_diag`, `abs_sub_diag_le` | 50–84 | Sedghi–Shobe–Aliouche $S$-metric axioms, symmetry, and 2-Lipschitz triangle bounds |
| `jachymski_cauchy_of_step_zero` | 148 | Non-circular Cauchy induction shared between `MzS` and `M_Rhoades` |
| `realSMetricSpace`, `realSMetric_complete`, `icc02SMetric_complete` | 265–400 | Real $S$-metric $\lvert x-z\rvert+\lvert x+z-2y\rvert$ and completeness on $\mathbb{R}$ and $[0,2]$ |
| `thm1_fixed_point` | 442 | Theorem 2.1 existence & uniqueness (with $\varphi(0)=0$ and non-circular Cauchy step) |
| `thm1_forces_continuity` | 618 | Proves `MzS` forces $\mathcal{S}(Tx,Tx,u) \le K\mathcal{S}(x,x,u)$ ($K<2$) and continuity at $u$ |
| `thm1_fails_without_phi_zero` | 734 | Counterexamples showing existence, uniqueness, and iff fail without $\varphi(0)=0$ |
| `example2_2_discrete_vs_real` | 874 | Verifies Example 2.2 on $\{0,2,4,8\}$ (continuous at $4$) and its failure on $\mathbb{R}$ |
| `thm3_power_iff_false` | 934 | Disproof of Theorem 2.4 (`T^[2] ≡ 0` discontinuous counterexample on $\mathbb{R}$) |
| `thm4_metric_fixed_point_and_continuity` | 1038 | Metric specialization Theorem 2.5 via `SimpleMetric.toSMetric` |
| `rhoades_S_metric_solution` | 1118 | Corrected $S$-metric Rhoades fixed-point and discontinuity iff theorem for `M_Rhoades` |
| `rhoades_discontinuous_witness` | 1334 | Verified discontinuous-at-fixed-point witness on complete $[0, 2]$ |
| `fixed_circle_theorem`, `fixed_disc_theorem` | 1521, 1559 | Theorem 3.2 and Corollary 3.3 (fixed circle and fixed disc for `IsSZamfirescuX0Map`) |
| `example3_4_fixed_circle_and_disc` | 1599 | Full verification of Example 3.4 on $\mathbb{R}$ |

## Prior work and contribution classification

The original fixed-point and discontinuity problem was formulated by B. E. Rhoades (*Contractive definitions and continuity*, Contemp. Math. 72, 1988). The $S$-metric axioms and basic properties are due to Sedghi, Shobe, and Aliouche (2012), the Jachymski induction technique to J. Jachymski (1994), and the specific $M_z^S$ and $\mathcal{S}$-Zamfirescu type $x_0$-mapping formulations (including Examples 1.4, 2.2, and 3.4 and Theorems 2.1, 2.4, 2.5, 3.2, and Corollary 3.3) to N. Özgür and N. Taş (`arXiv:1910.12304v1`).

This contribution provides a self-contained Lean 4 formalization establishing the valid results (with the missing $\varphi(0)=0$ and Cauchy repair for Section 2, and full verification for Section 3), machine-checking the exact continuity obstruction and counterexample refuting the paper's `MzS` discontinuity and power-map claims, and proving the corrected `M_Rhoades` fixed-point discontinuity theorem with a verified non-discrete discontinuous witness on $[0, 2]$. It **does not claim first mathematical discovery of Rhoades' problem, $S$-metrics, or Özgür–Taş's Section 3 fixed-circle construction**.

## Reproduce

From the Unsolved Science repository root:

```bash
python3 tools/lean_check.py --require-compile \
  submissions/solutions/ARXM-30093/artifacts/jakeybakeypants-rhoades-s-metric/RhoadesSMetric.lean
python3 tools/unsolved.py check \
  submissions/solutions/ARXM-30093/jakeybakeypants-rhoades-s-metric.json
python3 scripts/verify_submissions.py \
  submissions/solutions/ARXM-30093/jakeybakeypants-rhoades-s-metric.json
```

## References

- N. Özgür and N. Taş, *A New Solution to the Rhoades' Open Problem with an Application*, <https://arxiv.org/abs/1910.12304>
- B. E. Rhoades, *Contractive definitions and continuity*, Contemp. Math. 72 (1988), 233–245.
- S. Sedghi, N. Shobe, and A. Aliouche, *A generalization of fixed point theorems in $S$-metric spaces*, Mat. Vesnik 64 (2012), 258–266.
- R. P. Pant, *Discontinuity and fixed points*, J. Math. Anal. Appl. 240 (1999), 284–289.
- T. Zamfirescu, *Fix point theorems in metric spaces*, Arch. Math. 23 (1972), 292–298.
