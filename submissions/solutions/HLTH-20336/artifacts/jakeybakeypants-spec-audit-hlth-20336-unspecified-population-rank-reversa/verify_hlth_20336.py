from fractions import Fraction
from math import comb


def exact_risks(n, prevalence):
    baseline_risk = Fraction(0)
    candidate_risk = Fraction(0)
    for cases in range(n + 1):
        probability = comb(n, cases) * prevalence ** cases * (1 - prevalence) ** (n - cases)
        baseline = Fraction(cases, n)
        candidate = (baseline + Fraction(1, 2)) / 2
        baseline_risk += probability * (baseline - prevalence) ** 2
        candidate_risk += probability * (candidate - prevalence) ** 2
    return baseline_risk, candidate_risk


def main():
    n = 20
    balanced = exact_risks(n, Fraction(1, 2))
    lower = exact_risks(n, Fraction(1, 10))
    assert balanced == (Fraction(1, 80), Fraction(1, 320))
    assert lower == (Fraction(9, 2000), Fraction(329, 8000))
    assert balanced[1] < balanced[0] and lower[1] > lower[0]
    print('Exact prevalence estimation MSE with n=20')
    print('prevalence  baseline    candidate   candidate/baseline')
    for prevalence, (baseline, candidate) in [('0.50', balanced), ('0.10', lower)]:
        print(f'{prevalence:>10}  {float(baseline):.6f}    {float(candidate):.6f}    {float(candidate / baseline):.3f}x')
    print('The same candidate beats the same baseline at 50% prevalence and loses at 10%.')


if __name__ == '__main__':
    main()
