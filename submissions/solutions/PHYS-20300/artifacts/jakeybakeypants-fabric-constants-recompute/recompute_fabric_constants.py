#!/usr/bin/env python3
"""PHYS-20300 numeric check: re-evaluate every closed-form formula in
'The Al-Ani Fabric Theory: Complete Derivation of All Fundamental Constants...'
(doi:10.5281/zenodo.20466214, record 20466215, file all_constants.pdf, May 2026)
with the paper's OWN stated inputs, and compare with (a) the value the paper prints and
(b) the measured value (CODATA 2022, Mohr et al., RMP 97 025002, as shipped in
scipy.constants 1.18; tau mass from PDG).

Each row isolates one step: where the paper prints an intermediate number (e.g.
L_p = 1.616e-35 m, ln(lambda/L_p) = 130.28) that number is used as the input, so an error
in one step does not propagate into the next. Section numbers refer to the paper.
Standard library only; deterministic; runtime < 1 s.
"""
import json, math

# ---- the paper's inputs, as printed ----
Gam = 2.4e-18          # s^-1  (sec. 4.1)
lam = 6.17e21          # m     (sec. 4.2, 200 kpc)
t0 = 4.35e17           # s     (sec. 4.1)
c = 3.00e8             # m/s   (value the paper uses)
Lp = 1.616e-35         # m     (value the paper uses after sec. 5.3)
lnr = 130.28           # ln(lambda/Lp) as printed (sec. 6)
hbar = 1.055e-34       # J s   (value the paper uses after sec. 6)
me_kg = 9.109e-31      # kg    (needed to express m_e; paper uses 0.511 MeV)
kB, T, eta_grb = 1.38e-23, 2.725, 1.2e-3
lam_n = 1.46e-15       # m     (sec. 12)
G_used = 6.674e-11
MeV = 1.602176634e-13  # J
deg = math.degrees

# ---- measured values (CODATA 2022 via scipy.constants 1.18.1; PDG for m_tau) ----
REF = dict(hbar=1.0545718176461565e-34, G=6.6743e-11, alpha=0.0072973525643, Lp=1.616255e-35,
           me_MeV=0.51099895069, mmu_over_me=206.7682827, mtau_MeV=1776.86)

rows = []
def row(step, quantity, formula, recomputed, printed, unit, measured=None, note=""):
    r = dict(step=step, quantity=quantity, formula=formula, recomputed=float("%.4g" % recomputed),
             printed_in_paper=printed, unit=unit)
    if isinstance(printed, (int, float)) and printed:
        r["recomputed_over_printed"] = float("%.3g" % (recomputed / printed))
    if measured is not None:
        r["measured"] = measured
    if note: r["note"] = note
    rows.append(r)

row("4.1", "Gamma", "ln(1e5)/t0", math.log(1e5) / t0, 2.4e-18, "s^-1",
    note="ln(1e5) = 11.513 as printed, but 11.513/4.35e17 = 2.65e-17, 11x the printed value used everywhere after")
GL = Gam * lam
row("5.3", "(c/(Gamma*lambda))^13", "(c/(Gamma lambda))^13", (c / GL) ** 13, 3.82e56, "1")
row("5.3", "L_p", "lambda/(c/(Gamma lambda))^13", lam / (c / GL) ** 13, 1.616e-35, "m", REF["Lp"],
    note="10^(13*4.3065)=9.7e55, not 3.82e56, so the formula gives 6.4e-35 m, 4x the Planck length")
row("6", "hbar", "4 pi^2 eta kB T / ln(lambda/Lp)", 4 * math.pi ** 2 * eta_grb * kB * T / lnr, 1.055e-34, "J s (dimension of result: J s/m)", REF["hbar"])
row("7", "G", "c^4/(4 pi Gamma^2 lambda^4)", c ** 4 / (4 * math.pi * Gam ** 2 * lam ** 4), 6.67e-11, "SI (dimension of result: s^-2, not m^3 kg^-1 s^-2)", REF["G"])
row("8", "alpha", "Gamma Lp/(4 pi c)", Gam * Lp / (4 * math.pi * c), 1 / 137.036, "1 (dimension of result: 1)", REF["alpha"])
me_formula_kg = hbar * Gam / c ** 2
row("9", "m_e", "hbar Gamma/c^2", me_formula_kg * c ** 2 / MeV, 0.511, "MeV", REF["me_MeV"])
# lepton ratio
r_formula = math.exp(lnr / 24) * 0.9076
row("10.3", "m_mu/m_e", "exp(ln(lambda/Lp)/24) * 0.9076", r_formula, 206.768, "1", REF["mmu_over_me"],
    note="arithmetically consistent; but the sec. 10.2 integral it rests on, 8 pi lambda^3 *1.13/(8*(4/3) pi Lp^3), equals 0.85*(lambda/Lp)^3 ~ 1e169, not 0.9076")
eta_pack = 8 * math.pi * lam ** 3 * 1.13 / (8 * 4 / 3 * math.pi * Lp ** 3)
row("10.2", "packing efficiency eta", "8 pi lambda^3 f/(8 (4/3) pi Lp^3), f = 1.13", eta_pack, 0.9076, "1")
row("10.3", "m_tau", "m_e r^2", 0.511 * 206.768 ** 2, 1777.0, "MeV", REF["mtau_MeV"],
    note="0.511 x 206.768^2 = 21,846 MeV = 21.8 GeV, not 1.777 GeV")
row("11.2", "m_u", "m_e sqrt(3)", 0.511 * math.sqrt(3), 2.3, "MeV")
row("11.2", "m_b", "m_e r^3", 0.511 * 206.768 ** 3 / 1000, 4.18, "GeV")
row("11.2", "m_t", "m_e r^4", 0.511 * 206.768 ** 4 / 1000, 173.0, "GeV")
row("12", "CKM theta12", "arcsin(1/sqrt3)", deg(math.asin(1 / math.sqrt(3))), 13.0, "deg")
row("12", "CKM theta23", "arctan(Lp/lambda_n)", deg(math.atan(Lp / lam_n)), 2.4, "deg")
row("12", "CKM theta13", "Lp/lambda (rad)", deg(Lp / lam), 0.2, "deg")
row("12", "CKM delta_CP", "2 pi lambda_n/lambda (rad)", deg(2 * math.pi * lam_n / lam), 212.0, "deg",
    note="sec. 16 of the paper itself evaluates the same expression as 1.49e-36 rad")
row("14.3", "m_nu", "m_e (Gamma lambda/c)^2 1e-12", 0.511e6 * (GL / c) ** 2 * 1e-12, 0.08, "eV",
    note="m_e = 0.511 MeV = 5.11e5 eV; the printed 0.08 eV treats 0.511 as eV and drops 1e-12")
row("16", "baryon asymmetry", "(Gamma lambda/c) 1e-10", GL / c * 1e-10, 6.1e-10, "1")
row("17", "7Li/H", "(Gamma lambda/c)^2 1e-10", (GL / c) ** 2 * 1e-10, 1e-10, "1")
row("18", "rho_DE", "Gamma^2/(8 pi G) * c^2", Gam ** 2 / (8 * math.pi * G_used) * c ** 2, 5.8e-10, "J/m^3",
    note="Gamma^2/(8 pi G) is a mass density; the c^2 is inserted here to compare with the printed J/m^3")
Om = 0.685  # assumed: the paper does not print Omega_DE
H0_si = c / lam_n * (Gam * t0) / lnr / math.sqrt(Om)
row("18", "H0", "(c/lambda_n)(Gamma t0/ln(lambda/Lp))/sqrt(Omega_DE)", H0_si * 3.0857e19, 67.4, "km/s/Mpc",
    note="Omega_DE = 0.685 assumed (not printed); 1 Mpc = 3.0857e19 km")
row("19", "proton radius", "(hbar/(m_e c)) sqrt(Gamma lambda/c)", 386.16 * math.sqrt(GL / c), 0.84, "fm",
    note="386 fm x 0.00703 = 2.71 fm, not 0.84 fm")
row("20", "muon g-2 a_mu", "(Gamma/m_mu) 1e-9 with m_mu = 1.88e-28 kg", Gam / 1.88e-28 * 1e-9, 2.5e-9, "(dimension of result: s^-1 kg^-1)")
Nm = math.sqrt(3.82e56) / lnr * 7e15
row("21", "Yang-Mills gap", "(hbar Gamma/c^2) * sqrt(lambda/Lp)/ln(lambda/Lp) * 7e15", me_formula_kg * Nm * c ** 2 / MeV / 1000, 1.65, "GeV",
    note="arithmetically consistent; the factor 7e15 is not derived in the text")
row("23", "M_Pl/M_weak", "lambda/Lp", 3.82e56, 1e17, "1")

def agrees(r):
    q = r.get("recomputed_over_printed")
    return q is not None and abs(q - 1) < 0.05
n_ok = sum(agrees(r) for r in rows)
facs = [max(q, 1 / q) for q in (r["recomputed_over_printed"] for r in rows if not agrees(r))]
res = dict(problem_id="PHYS-20300", source="doi:10.5281/zenodo.20466214 (record 20466215, all_constants.pdf)",
           method="each printed formula re-evaluated with the paper's own printed inputs",
           rows=rows, n_rows=len(rows), n_recomputed_within_5pct_of_printed=n_ok,
           agreeing_steps=[r["quantity"] for r in rows if agrees(r)],
           summary=("%d of %d printed results are reproduced (within 5%%) by their own formulas and inputs; the rest "
                    "differ by factors from %.1f to %.0e, and three formulas (hbar, G, a_mu) "
                    "do not have the dimension of the quantity they are said to give.") % (n_ok, len(rows), min(facs), max(facs)))
json.dump(res, open("results_fabric_constants.json", "w"), indent=1)
for r in rows:
    print("%-5s %-24s recomputed %-11.4g printed %-11s ratio %s" % (r["step"], r["quantity"], r["recomputed"], r["printed_in_paper"], r.get("recomputed_over_printed")))
print(res["summary"])
