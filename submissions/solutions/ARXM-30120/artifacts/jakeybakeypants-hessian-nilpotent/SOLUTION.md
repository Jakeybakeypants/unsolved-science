# ARXM-30120: Resolutions of Open Problem 4.8(a) and Open Problem 5.2 on Hessian Nilpotent Polynomials and Formal Power Series

Contributor: **jakeybakeypants**  
Formalization: **Lean 4** (compiled locally on Lean v4.33.1 and checked via `lean-verify` CI on Lean v4.36.0)  
Verification script: **Python 3.12** (exact rational / Gaussian-rational power-series arithmetic over $\mathbb{Q}[i]$)

---

## Result and Scope

The catalog entry `ARXM-30120` refers to Wenhua Zhao, *Some Properties of and Open Problems on Hessian Nilpotent Polynomials*, arXiv:0704.1689v2 (*Ann. Polon. Math.* **93** (2008), 135–162). The paper studies Hessian nilpotent (HN) polynomials and formal power series—objects arising from the symmetric and homogeneous reductions of the Jacobian Conjecture and its equivalent Vanishing Conjecture—and poses several conjectures and open problems.

This submission completely resolves **two explicit open problems** from the paper with machine-checked Lean 4 proofs (zero `sorry`, zero custom axioms) and an exact symbolic Python verification script:

1. **Open Problem 4.8(a) (`\label{slf-prob}`, Section 4: *Decide whether or not all self-inverting polynomials or formal power series are HN*):**
   - **Polynomial case (Affirmative):** Every self-inverting multivariate polynomial $P \in R[z_1, \dots, z_n]$ over any commutative integral domain $R$ of characteristic $0$ is Hessian nilpotent, with $(\operatorname{Hes} P)^n = 0$ (even without assuming $o(P) \ge 2$ or $(\operatorname{Hes} P)(0)$ nilpotent). Formalized in `HessianNilpotent.polynomial_selfInverting_isHN`.
   - **Formal power series case (Negative):** There exists an explicit convergent 3-variable self-inverting formal power series of order $3$ (hence $(\operatorname{Hes} P)(0) = 0$) whose Hessian is **not** nilpotent:
     $$P_{4.8}(z_1, z_2, z_3) = u(z)^3, \qquad u(z) := z_1 - i z_2 + \frac{z_3^2}{1 + z_1 + i z_2} \in \mathbb{C}[[z_1, z_2, z_3]].$$
     $P_{4.8}$ satisfies $\langle \nabla P_{4.8}, \nabla P_{4.8} \rangle = 0$ and exact compositional self-inversion $F(G(z)) = z$, $G(F(z)) = z$ for $F(z) = z - \nabla P_{4.8}(z)$ and $G(z) = z + \nabla P_{4.8}(z)$, yet
     $$\operatorname{Tr}(\operatorname{Hes} P_{4.8}) = \Delta P_{4.8} = \frac{6 u(z)^2}{1 + z_1 + i z_2} \neq 0,$$
     contradicting nilpotency of $\operatorname{Hes} P_{4.8}$. Formalized in `HessianNilpotent.powerSeries_selfInverting_not_isHN` and packaged with the polynomial result in `HessianNilpotent.openProblem_4_8_a`.

2. **Open Problem 5.2 (`\label{pVC-prob}`, Section 5: *Find an HN formal power series $P(z) \in \mathbb{C}[[z]] \setminus \mathbb{C}[z]$, if there are any, such that the Vanishing Conjecture fails for $P(z)$*):**
   - **Affirmative resolution (Explicit counterexample):** Over $n = 4$ complex variables $(z_1, z_2, z_3, z_4)$, consider
     $$P_{5.2}(z) = z_3 (z_1 + i z_2)^2 + \psi(z_3 + i z_4), \qquad \psi(w) := \frac{w^3}{1 - w} = \sum_{k=3}^\infty w^k \in \mathbb{C}[[z_1, z_2, z_3, z_4]].$$
     We prove:
     - $P_{5.2} \notin \mathbb{C}[z]$ (for every $k \ge 0$, the coefficient of $z_3^{k+3}$ is $1$), and $o(P_{5.2}) \ge 3$;
     - $P_{5.2}$ is Hessian nilpotent: $(\operatorname{Hes} P_{5.2})^4 = 0$ identically in $M_4(\mathbb{C}[[z]])$, and $\Delta^m (P_{5.2}^m) = 0$ for all $m \ge 1$;
     - Yet the Vanishing Conjecture fails at **every** $m \ge 0$: $\Delta^m(P_{5.2}^{m+1}) \neq 0$ for all $m \in \mathbb{N}$, with exact closed formula for $m \ge 2$:
       $$\Delta^m\bigl(P_{5.2}^{m+1}\bigr) = 2^m (m+1)!\, (z_1 + i z_2)^{2m}\, \psi^{(m)}(z_3 + i z_4) \neq 0.$$
     Formalized in `HessianNilpotent.powerSeries_hn_vanishing_counterexample` and `HessianNilpotent.openProblem_5_2`.

### Explicitly Unaddressed Open Problems in arXiv:0704.1689v2

This contribution does **not** solve or claim to solve the remaining open conjectures/problems in the paper:
- **Conjecture 1.1 (`\label{VC}`):** The Vanishing Conjecture for HN polynomials (equivalent to the Jacobian Conjecture).
- **Open Problem 4.8(b) (`\label{slf-prob}` part (b)):** Complete classification of all (HN) self-inverting polynomials and formal power series.
- **Conjecture 6.4 (`\label{Conj-4.3-HNP}`):** Whether $\Delta^m P^m = 0$ for $m \gg 0$ implies $P$ is HN.
- **Open Problem 8.4 (`\label{grf-prob}`):** Graph-theoretic criteria for $\mathcal{G}(P)$ ensuring HN or VC.

---

## Proof Sketches

### 1. Polynomial Self-Inversion Implies Hessian Nilpotency (`polynomial_selfInverting_isHN`)

Let $P \in R[z_1, \dots, z_n]$ over an integral domain $R$ of characteristic $0$, and assume $G(\nabla P) = \nabla P$ where $G(z) = z + \nabla P(z)$ (for instance, whenever $F(G(z)) = z$ with $F(z) = z - \nabla P(z)$; proved in `polyIsSelfInverting_of_right_inv`).

1. **Orbit iteration (`poly_orbit_iterate`):** By induction on $k \in \mathbb{N}$, the $k$-fold composition satisfies $G^{\circ k}(z) = z + k \nabla P(z)$, so $(\nabla P)(z + k \nabla P(z)) = (\nabla P)(z)$ for every $k \in \mathbb{N}$.
2. **Polynomial identity in a formal parameter $t$:** Treating the difference $(\nabla P)(z + t \nabla P(z)) - (\nabla P)(z)$ as a polynomial in $(z, t)$, each coefficient in $R[t]$ vanishes at infinitely many elements $\{k \cdot 1_R : k \in \mathbb{N}\} \subset R$ (using `[CharZero R]`). Over an integral domain `R`, a univariate polynomial with infinitely many roots is zero, so $(\nabla P)(z + t \nabla P(z)) = (\nabla P)(z)$ holds identically in $R[t][z]$.
3. **Jacobian/Hessian inversion identity:** Differentiating $(\nabla P)(z + t \nabla P(z)) = (\nabla P)(z)$ via the multivariable chain rule (`mvpoly_pderiv_aeval`) and symmetry of mixed partials (`mvpoly_pderiv_comm`) gives $B (I + t A) = A$, where $A = \operatorname{Hes} P$ and $B = (\operatorname{Hes} P)(z + t \nabla P(z))$. Hence
   $$(I - t B)(I + t A) = I.$$
4. **Determinant and Cayley–Hamilton:** Taking determinants yields $(1 - \dots) \cdot \det(I + t A) = 1$ in $(R[t])[z]$. Because $R$ is an integral domain, $(R[t])[z]$ is reduced (`MvPolynomial.isUnit_iff_eq_C_of_isReduced`), so its only units are units of $R$ (`Polynomial.isUnit_iff`). Evaluating at $t = 0$ gives $\det(I + t A) = 1$. Substituting $t \mapsto -T$ sends $\det(I + t A)$ to the reversed characteristic polynomial `charpolyRev` of `polyHessian P`, giving $\operatorname{charpolyRev}(\operatorname{Hes} P) = 1$, hence $\operatorname{charpoly}(\operatorname{Hes} P) = T^n$ (`charpoly_eq_X_pow_of_charpolyRev_eq_one`), and finally $(\operatorname{Hes} P)^n = 0$ by Cayley–Hamilton (`Matrix.aeval_self_charpoly`).

### 2. Counterexample to Open Problem 4.8(a) for Formal Power Series (`powerSeries_selfInverting_not_isHN`)

In $\mathbb{C}[[z_0, z_1, z_2]]$ (indexing `Fin 3` from `0`), put $x = z_0 + i z_1$, $y = z_0 - i z_1$, $w = z_2$, $R = w (1 + x)^{-1}$, $u = y + w^2 (1 + x)^{-1}$, and $P = u^3$.

- **Order and zero Hessian at $0$:** Because $u$ has zero constant term, $o(P) \ge 3$, so all second-order partial derivatives of $P$ vanish at $0$.
- **Gradient isotropy (`fpsGradSq ce48 = 0`):** Computing partials of $u$ yields
  $$\partial_0 u = 1 - R^2, \qquad \partial_1 u = -i (1 + R^2), \qquad \partial_2 u = 2 R.$$
  Since $(1 - R^2)^2 + (-i(1 + R^2))^2 + (2R)^2 = (1 - 2R^2 + R^4) - (1 + 2R^2 + R^4) + 4R^2 = 0$, we obtain $\langle \nabla P, \nabla P \rangle = 0$.
- **Exact compositional self-inversion (`FpsIsSelfInverting ce48`):** For any $s \in \mathbb{C}$, let $g(z) = z + s \nabla P(z) = z + f(z) \nabla u(z)$ with $f = 3 s u^2$. Substitution (`ce48_subst_aux`) gives:
  $$x \circ g = x + 2 f, \qquad y \circ g = y - 2 f R^2, \qquad w \circ g = w + 2 f R.$$
  Consequently $(w \circ g) = R \cdot (1 + x \circ g)$, which multiplies by $(1 + x \circ g)^{-1}$ to give $R \circ g = R$, and therefore $u \circ g = (y - 2f R^2) + (w + 2f R) R = y + w R = u$, so $(\nabla P) \circ g = \nabla P$. Taking $s = \pm 1$ proves both $F(G(z)) = z$ and $G(F(z)) = z$ directly via `MvPowerSeries.subst`.
- **Non-nilpotency of $\operatorname{Hes} P$:** Computing the diagonal entries of $\operatorname{Hes} P$:
  $$\partial_0^2 P = 6 u (1 - R^2)^2 + 6 u^2 w^2 (1 + x)^{-3},$$
  $$\partial_1^2 P = -6 u (1 + R^2)^2 - 6 u^2 w^2 (1 + x)^{-3},$$
  $$\partial_2^2 P = 24 u R^2 + 6 u^2 (1 + x)^{-1}.$$
  Their sum cancels identically to $\operatorname{Tr}(\operatorname{Hes} P) = 6 u^2 (1 + x)^{-1} \neq 0$ (as $u$ has nonzero $z_2^2$-coefficient $1$ and $\mathbb{C}[[z_0, z_1, z_2]]$ is an integral domain). Since the trace of any nilpotent matrix over a commutative ring is nilpotent (`Matrix.isNilpotent_trace_of_isNilpotent`) and $\mathbb{C}[[z_0, z_1, z_2]]$ is reduced, $\operatorname{Hes} P$ is not nilpotent.

### 3. Counterexample to Open Problem 5.2 (`powerSeries_hn_vanishing_counterexample`)

In $\mathbb{C}[[z_0, z_1, z_2, z_3]]$ (indexing `Fin 4` from `0`), put $x = z_0 + i z_1$, $w = z_2 + i z_3$, $\psi = w^3 (1 - w)^{-1}$, and
$$P = z_2 x^2 + \psi.$$

- **Non-polynomiality and order (`ce52_not_polynomial`, `ce52_order_ge_three`):** Setting $z_0 = z_1 = z_3 = 0$ leaves $\psi(z_2, 0) = \sum_{k \ge 3} z_2^k$; Lean verifies `[z_2^{k+3}] P = 1` for every $k \in \mathbb{N}$ (`coeff_ce52_single2`), so $P$ agrees with no polynomial. Moreover $o(P) \ge 3$.
- **Hessian nilpotency (`ce52_hessian_pow_four`):** Let $\psi_2 := \partial_2^2 \psi$. Because $\partial_1 \psi = \partial_0 \psi = 0$ and $\partial_3 \psi = i \partial_2 \psi$, explicit block computation of $H = \operatorname{Hes} P$, $H^2$, and $H^4 = H^2 \cdot H^2$ yields $H^4 = 0$ identically in $M_4(\mathbb{C}[[z]])$.
- **Exact Laplacian calculus via isotropic Cauchy–Riemann classes (`IsIso01`, `IsIso23`):** Define `IsIso01 F` ($\partial_1 F = i \partial_0 F$) and `IsIso23 F` ($\partial_3 F = i \partial_2 F$). These subspaces are closed under products, powers, and $\partial_2$, and are annihilated by the sub-Laplacians $\Delta_{01} = \partial_0^2 + \partial_1^2$ and $\Delta_{23} = \partial_2^2 + \partial_3^2$. For any `F` satisfying both conditions,
  $$\Delta(z_2^0 F) = 0, \qquad \Delta(z_2 F) = 2 \partial_2 F, \qquad \Delta(z_2^{b+2} F) = (b+2)(b+1) z_2^b F + 2(b+2) z_2^{b+1} \partial_2 F.$$
  Strong induction (`lap_pow_X2_mul_eq_zero_of_lt`, `lap_pow_X2_mul_eq`, `lap_pow_X2_mul_of_D2_zero`) yields:
  - $\Delta^m(z_2^a F) = 0$ whenever $a < m$, or whenever $a < 2m$ and $\partial_2 F = 0$;
  - $\Delta^a(z_2^a F) = 2^a a!\, \partial_2^a F$.
- **Vanishing on $P^m$ vs. Non-vanishing on $P^{m+1}$:** Expanding $P^N = \sum_{a=0}^N \binom{N}{a} z_2^a x^{2a} \psi^{N-a}$ (`ce52_pow_expand`), every factor $F = x^{2a} \psi^{N-a}$ satisfies `IsIso01` and `IsIso23`:
  - For $N = m \ge 1$, terms with $a < m$ are killed by $a < m$, and the $a = m$ term has $F = x^{2m}$ with $\partial_2(x^{2m}) = 0$ and $m < 2m$. Hence $\Delta^m(P^m) = 0$ for every $m \ge 1$ (`ce52_laplacian_pow_self_eq_zero`).
  - For $N = m + 1$ with $m \ge 2$, terms with $a < m$ and $a = m + 1$ vanish similarly, leaving only $a = m$:
    $$\Delta^m(P^{m+1}) = 2^m (m+1)!\, x^{2m} \partial_2^m \psi \neq 0,$$
    since $[z_2^3](\partial_2^m \psi) = (m+3)(m+2)\cdots 4 \neq 0$ (`pderiv2_iter_psi52_ne_zero`). The remaining cases $m = 0$ ($[z_2^3] P = 1 \neq 0$) and $m = 1$ ($[z_0^4] \Delta(P^2) = 2 \neq 0$) are also proved nonvanishing, completing `powerSeries_hn_vanishing_counterexample`.

---

## Theorem Map (`HessianNilpotent.lean`)

| Paper Reference | Formal Declaration | Result Summary |
|---|---|---|
| Open Prob. 4.8(a) (poly) | `HessianNilpotent.polynomial_selfInverting_isHN` | Self-inverting $P \in R[z]$ ($\operatorname{char} R = 0$, domain) has $(\operatorname{Hes} P)^n = 0$ |
| Open Prob. 4.8(a) (impl.) | `HessianNilpotent.polyIsSelfInverting_of_right_inv` | $F(G(z)) = z$ implies `PolyIsSelfInverting P` |
| Open Prob. 4.8(a) (FPS) | `HessianNilpotent.powerSeries_selfInverting_not_isHN` | `ce48` ($n=3$) has order $\ge 3$, self-inverting & isotropic, $\operatorname{Tr}(\operatorname{Hes} ce48) \neq 0$ |
| Open Prob. 4.8(a) (pkg) | `HessianNilpotent.openProblem_4_8_a` | Combined polynomial theorem + FPS counterexample |
| Open Prob. 5.2 (non-poly) | `HessianNilpotent.ce52_not_polynomial` | `ce52` ($n=4$) is not in $\mathbb{C}[z]$ |
| Open Prob. 5.2 (order) | `HessianNilpotent.ce52_order_ge_three` | $3 \le \operatorname{order}(ce52)$ |
| Open Prob. 5.2 (HN) | `HessianNilpotent.ce52_hessian_pow_four` | $(\operatorname{Hes} ce52)^4 = 0$ identically |
| Open Prob. 5.2 (Lap HN) | `HessianNilpotent.ce52_laplacian_pow_self_eq_zero` | $\Delta^m(ce52^m) = 0$ for all $m \ge 1$ |
| Open Prob. 5.2 (VC fail) | `HessianNilpotent.ce52_laplacian_pow_succ_formula` | Exact formula for $\Delta^m(ce52^{m+1})$ ($m \ge 2$) |
| Open Prob. 5.2 (pkg) | `HessianNilpotent.powerSeries_hn_vanishing_counterexample` & `openProblem_5_2` | Non-polynomial HN formal power series violating VC for all $m \in \mathbb{N}$ |

---

## Prior Work and Attribution

1. **Proposition 1.1 of de Bondt (2006) (`[B]` in Zhao):** M. de Bondt (*Quasi-translations and Counterexamples to the Homogeneous Dependence Problem*, *Proc. Amer. Math. Soc.* **134** (2006), no. 10, 2849–2856) proved that every polynomial quasi-translation $F(z) = z - H(z)$ has nilpotent Jacobian $JH(z)$, which already covers the polynomial quasi-translation case of Open Problem 4.8(a) under Zhao's Definition 4.1 hypotheses ($o(P) \ge 2$ and $(\operatorname{Hes} P)(0)$ nilpotent). Our theorem `polynomial_selfInverting_isHN` supplies a self-contained Lean 4 proof directly from $G(\nabla P) = \nabla P$ over any characteristic-zero integral domain without those local assumptions.
2. **Zhao (2007/2008):** Proposition 1.2 (`Crit-1`, characterization of HN via $\Delta^m P^m = 0$), Theorem 1.3 (`E-Q`), Proposition 4.3 (`slf-MainThm-1`, characterization $\langle \nabla P, \nabla P \rangle = 0$ assuming $(\operatorname{Hes} P)(0)$ nilpotent), and Proposition 5.1 (`pVC-MainThm`, positive-characteristic VC) are results of Zhao (`arXiv:0704.1689v2`, building on `math.CV/0409534`). Note how `ce48` resolves the formal power series side of Open Problem 4.8(a) negatively even under $(\operatorname{Hes} P)(0) = 0$, and how `ce52` resolves Open Problem 5.2 affirmatively by explicitly separating the complex formal-power-series setting from the positive-characteristic theorem of Proposition 5.1.

---

## Reproduction

1. **Exact symbolic verification (Python 3.12, zero external dependencies):**
   ```bash
   python3 submissions/solutions/ARXM-30120/artifacts/jakeybakeypants-hessian-nilpotent/verify_arxm30120.py
   ```
   Verifies `ce48` over $\mathbb{Q}[i]$ up to total degree $10$ (compositional inversion through degree $7$) and `ce52` over $\mathbb{Q}[i]$ up to total degree $12$ (nilpotency $(\operatorname{Hes} P)^4 = 0$, $\Delta^m P^m = 0$ for $m = 1..5$, and $\Delta^m P^{m+1}$ exact formula for $m = 2..4$ plus $m = 0, 1$).

2. **Lean 4 formal verification and repository checks:**
   ```bash
   cd formal && lake exe cache get
   cd ..
   python3 tools/lean_check.py --require-compile submissions/solutions/ARXM-30120/artifacts/jakeybakeypants-hessian-nilpotent/HessianNilpotent.lean
   python3 tools/unsolved.py check submissions/solutions/ARXM-30120/jakeybakeypants-hessian-nilpotent-open-problems.json
   python3 scripts/verify_submissions.py --base upstream/main
   ```
   Every `#print axioms` audit confirms only `[propext, Classical.choice, Quot.sound]` with zero `sorryAx` and zero custom axioms.

---

## References

- W. Zhao, *Some Properties of and Open Problems on Hessian Nilpotent Polynomials*, arXiv:0704.1689v2 (<https://arxiv.org/abs/0704.1689v2>); *Ann. Polon. Math.* **93** (2008), 135–162.
- M. de Bondt, *Quasi-translations and Counterexamples to the Homogeneous Dependence Problem*, *Proc. Amer. Math. Soc.* **134** (2006), no. 10, 2849–2856 (<https://doi.org/10.1090/S0002-9939-06-08335-3>).
- W. Zhao, *Hessian Nilpotent Polynomials and the Jacobian Conjecture*, *Trans. Amer. Math. Soc.* **359** (2007), no. 1, 249–274 (<https://arxiv.org/abs/math/0409534>).
