import math
from fractions import Fraction


def tent_step(x: Fraction) -> Fraction:
    if x <= Fraction(1, 2):
        return 2 * x
    return 2 * (1 - x)


def monotone_trap_step(x: Fraction) -> Fraction:
    two_x = 2 * x
    half = Fraction(1, 2)
    return two_x if two_x < half else half


def check_dyadic_collapse(bits: int = 10) -> dict:
    denom = 1 << bits
    total = denom + 1
    collapsed = 0
    max_steps = 0
    for k in range(total):
        x = Fraction(k, denom)
        steps = 0
        while x != 0 and steps <= bits + 2:
            x = tent_step(x)
            steps += 1
        if x == 0:
            collapsed += 1
        if steps > max_steps:
            max_steps = steps
    return {
        "bits": bits,
        "total_dyadics": total,
        "collapsed_to_zero": collapsed,
        "max_steps": max_steps,
    }


def check_rational_li_yorke(max_den: int = 15) -> dict:
    rationals = sorted({Fraction(p, q) for q in range(1, max_den + 1) for p in range(0, q + 1)})
    common_lcm = math.lcm(*range(1, max_den + 1))
    orbits = {}
    for x0 in rationals:
        seen = {}
        seq = []
        x = x0
        step = 0
        while x not in seen:
            seen[x] = step
            seq.append(int(x * common_lcm))
            x = tent_step(x)
            step += 1
        c_start = seen[x]
        orbits[x0] = (seq[:c_start], seq[c_start:])

    pairs = 0
    scrambled = 0
    n = len(rationals)
    for i in range(n):
        pre_i, cyc_i = orbits[rationals[i]]
        len_pre_i, len_cyc_i = len(pre_i), len(cyc_i)
        for j in range(i + 1, n):
            pairs += 1
            pre_j, cyc_j = orbits[rationals[j]]
            len_pre_j, len_cyc_j = len(pre_j), len(cyc_j)
            offset = max(len_pre_i, len_pre_j)
            period = math.lcm(len_cyc_i, len_cyc_j)
            min_d = common_lcm + 1
            max_d = 0
            for t in range(period):
                xi = cyc_i[(offset - len_pre_i + t) % len_cyc_i]
                xj = cyc_j[(offset - len_pre_j + t) % len_cyc_j]
                d = abs(xi - xj)
                if d < min_d:
                    min_d = d
                if d > max_d:
                    max_d = d
            if min_d == 0 and max_d > 0:
                scrambled += 1

    return {
        "max_denominator": max_den,
        "rational_points": n,
        "pairs_checked": pairs,
        "li_yorke_scrambled_pairs": scrambled,
    }


def check_finite_horizon_spoof(horizon: int = 80) -> dict:
    x = Fraction(1, 1 << (horizon + 2))
    y = Fraction(3, 1 << (horizon + 3))
    init_dist = abs(x - y)
    half = Fraction(1, 2)
    quarter = Fraction(1, 4)
    sum_log_deriv = 0.0
    exact_match_steps = 0

    for _ in range(horizon):
        x_tent = tent_step(x)
        y_tent = tent_step(y)
        x_trap = monotone_trap_step(x)
        y_trap = monotone_trap_step(y)
        if x_tent == x_trap and y_tent == y_trap:
            exact_match_steps += 1
        if x < quarter:
            sum_log_deriv += math.log(2.0)
        x, y = x_trap, y_trap

    horizon_dist = abs(x - y)
    growth_factor = float(horizon_dist / init_dist)
    finite_lyapunov = sum_log_deriv / horizon

    for _ in range(5):
        x = monotone_trap_step(x)
        y = monotone_trap_step(y)
    asymptotic_dist = abs(x - y)

    return {
        "horizon": horizon,
        "exact_match_steps_with_tent": exact_match_steps,
        "finite_time_lyapunov": round(finite_lyapunov, 6),
        "true_tent_lyapunov": round(math.log(2.0), 6),
        "pair_growth_factor_at_horizon": growth_factor,
        "post_trap_x": str(x),
        "post_trap_y": str(y),
        "post_trap_distance": float(asymptotic_dist),
        "collapsed_to_fixed_point": x == half and y == half,
    }


def check_chaos_definition_gap(word_len: int = 20) -> dict:
    w0, w1 = "0", "01"
    for _ in range(14):
        w0, w1 = w1, w1 + w0
    sturmian_factors = {w1[i : i + word_len] for i in range(len(w1) - word_len + 1)}
    sturmian_complexity = len(sturmian_factors)
    full_shift_complexity = 1 << word_len
    return {
        "word_length": word_len,
        "sturmian_subword_complexity": sturmian_complexity,
        "sturmian_empirical_entropy": round(math.log(sturmian_complexity) / word_len, 6),
        "full_shift_complexity": full_shift_complexity,
        "full_shift_entropy": round(math.log(full_shift_complexity) / word_len, 6),
    }


def main() -> None:
    print("FORM-20345 Spec Audit Verification (Exact Rational Arithmetic)")
    print("1. Dyadic collapse of chaotic tent map:", check_dyadic_collapse())
    print("2. Exact-rational Li-Yorke impossibility:", check_rational_li_yorke())
    print("3. Finite-horizon spoof on non-chaotic map:", check_finite_horizon_spoof())
    print("4. Chaos notion divergence (entropy vs minimality):", check_chaos_definition_gap())


if __name__ == "__main__":
    main()
