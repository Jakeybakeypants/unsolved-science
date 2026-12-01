from fractions import Fraction as F


def observational_moments(beta, gamma, var_u, var_e):
    # P = gamma*Y + U; Y = beta*P + E, with independent Gaussian shocks.
    d = 1 - beta * gamma
    assert abs(beta * gamma) < 1
    assert var_u > 0 and var_e > 0
    var_p = (var_u + gamma * gamma * var_e) / (d * d)
    var_y = (beta * beta * var_u + var_e) / (d * d)
    cov = (beta * var_u + gamma * var_e) / (d * d)
    return var_p, var_y, cov


def main():
    # Centered purchases P and centered output Y, in standardized units.
    models = (
        ('A', F(2, 5), F(-3, 4), F(13, 16), F(39, 25)),
        ('B', F(-2, 5), F(-1, 8), F(57, 64), F(19, 25)),
    )
    effects = []
    for name, beta, gamma, var_u, var_e in models:
        var_p, var_y, cov = observational_moments(beta, gamma, var_u, var_e)
        assert (var_p, var_y, cov) == (1, 1, F(-1, 2))
        slope = cov / var_p
        baseline_mse = var_y
        prediction_mse = var_y - cov * cov / var_p
        improvement = (baseline_mse - prediction_mse) / baseline_mse
        assert prediction_mse == F(3, 4) and improvement == F(1, 4)
        # Intervening on P replaces the policy reaction equation.
        mean_y_do_zero = beta * 0
        mean_y_do_one = beta * 1
        effect = mean_y_do_one - mean_y_do_zero
        effects.append(effect)
        print(f'Model {name}: Var(P)={var_p}, Var(Y)={var_y}, Cov(P,Y)={cov}')
        print(f'  Observational predictor: {slope} * P')
        print(f'  Exact test MSE: {prediction_mse} vs illustrative baseline {baseline_mse} ({float(improvement):.0%} lower)')
        print(f'  Causal effect of setting purchases from 0 to 1: {float(effect):+.2f}')
    assert effects[0] == -effects[1] and effects[0] != 0
    print('Equal means and covariances imply identical joint Gaussian observational laws.')
    print('Baseline improvement is identical, but intervention effects have opposite signs.')
    print('Specification counterexample only: no live adapter or official baseline was tested.')


if __name__ == '__main__':
    main()
