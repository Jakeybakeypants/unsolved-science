# PHYS-0006 verifier: superradiant bound states on Kerr

`verify.py` checks claimed quasi-bound-state frequencies of a massive scalar field on a Kerr black hole
(the linear superradiant instability, the "benchmark Kerr growth rates" in PHYS-0006's verification
criteria). For each claimed mode it recomputes `M*omega` independently with Leaver's continued fraction
(Dolan, PRD 76, 084001 (2007), arXiv:0705.2880), starting from the hydrogenic level of the stated
`(l, m, n)` rather than from the claim, and compares with fixed tolerances. It also requires the growth
sign to match the superradiance condition `Re(omega) < m Omega_H`.

It does **not** check nonlinear backreaction, saturation or gravitational-wave signatures. A passing
payload is reported as `record_status: linear_benchmark_match`, not as a solution.

```
pip install mpmath==1.3.0
python tools/unsolved.py verify PHYS-0006 verifiers/phys-0006-superradiance/example_dolan2007_peak.json   # exit 0
python verifiers/phys-0006-superradiance/verify.py verifiers/phys-0006-superradiance/example_wrong_rate.json  # exit 1
```

Payload:

```json
{"modes": [{"a": 0.99, "alpha": 0.42, "l": 1, "m": 1, "n": 0,
            "omega_re": 0.40880556496825726, "omega_im": 1.5038646925499087e-07}]}
```

`alpha = M*mu`. Domain: `0 <= a <= 0.998`, `0 < alpha <= 0.6`, `0 <= l <= 3`, `|m| <= l`, `0 <= n <= 3`, at most
12 modes. Tolerances are fixed in the code: `|dRe| <= 1e-6 alpha` and `|dIm| <= 1e-2 |Im| + 1e-18`.

## Validation (`benchmark.py` writes `benchmark_results.json`, about 9 minutes)

| Check | Result |
| --- | --- |
| V1 massless limit: Schwarzschild scalar QNMs l = 0, 1, 2 | within 3e-7 of Berti-Cardoso-Starinets (arXiv:0905.2975) |
| V2 hydrogenic spectrum, 36 modes (a = 0, 0.5, 0.99; alpha = 0.05, 0.1, 0.2; l = 0, 1, 2) | labels confirmed; Re within 2 alpha^5 of the alpha^5 level formula (arXiv:1804.03208) for l >= 1, within 15 alpha^5 for l = 0, whose spin-dependent alpha^5 term that formula lacks (measured coefficient 5 to 11, smooth in alpha) |
| V3 superradiant cutoff, a = 0.99, l = m = 1 | growth exactly when Re(omega) < Omega_H; Im(omega) = 0 at Re(omega) = Omega_H to 1e-15 |
| V4 small coupling | Im(omega) / [(1/48)(a - 2 alpha r_+) alpha^9] rises monotonically to 1 as alpha -> 0 (0.83 at alpha = 0.02) |
| V5 peak growth rate, a = 0.99, l = m = 1, n = 0 | max M omega_I = 1.504e-7 at M mu = 0.421 (Dolan 2007: ~1.5e-7 near 0.42) |
| V6 spin dependence, alpha = 0.3 | decays for a = 0, 0.3, 0.6; grows for a = 0.9, 0.99, matching Omega_H > Re(omega) |

The continued fraction is not divided by `beta_0`: in the hydrogenic limit `beta_0` vanishes at the
`n = l^2` level (the l = 0 ground state), and the normalised function has a pole next to that root.
