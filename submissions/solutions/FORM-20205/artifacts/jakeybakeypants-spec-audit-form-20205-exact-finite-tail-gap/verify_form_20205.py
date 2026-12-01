from fractions import Fraction as Q

# Let E(n) = H_n - log(n) - gamma and R(n) = E(n) - 1/(2n) + 1/(12n^2).
# Binet's digamma integral gives R(n) = 2/n^4 times the integral over t > 0
# of t^3 / ((1 + t^2/n^2) * (exp(2*pi*t) - 1)). Apply 1-u < 1/(1+u) < 1
# for u > 0. The doubled third and fifth moments of 1/(exp(2*pi*t)-1)
# are 1/120 and 1/252, giving strict rational bounds on R(n).
# The audited predicate is E(n) > 1/(2n) - (1/12 - delta)/n^2.
# Its sign is exactly the sign of n^2*R(n) - delta.

delta = Q(1, 240_000_000)


def margin_bounds(n):
    upper = Q(1, 120 * n**2)
    lower = upper - Q(1, 252 * n**4)
    return lower - delta, upper - delta


def main():
    last_pass = 1414
    smallest_lower = min(margin_bounds(n)[0] for n in range(1, last_pass + 1))
    assert smallest_lower > 0
    first_failure = last_pass + 1
    _, failure_upper = margin_bounds(first_failure)
    assert failure_upper < 0
    print(f'Exact positive certificates: {last_pass}/{last_pass} for n=1 through {last_pass}')
    print(f'Minimum certified lower bound on scaled margin: {smallest_lower}')
    print(f'First counterexample: n={first_failure}; certified upper bound on scaled margin: {failure_upper}')
    print('All sign decisions use exact fractions; no numerical value of gamma or log is evaluated.')


if __name__ == '__main__':
    main()
